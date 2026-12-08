"""Cryptographic JWT/JWS verifier backed by statically configured JWKS endpoints.

Issuer selection is limited to an out-of-band allowlist. Token-controlled jku/x5u
headers are rejected. Network JWKS clients are created once and use bounded
timeouts and caches. This module does not perform OIDC discovery.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlparse

import jwt
from jwt import PyJWKClient


@dataclass(frozen=True)
class JWKSIssuerConfig:
    issuer: str
    audience: str
    jwks_url: str
    algorithms: tuple[str, ...]
    timeout_seconds: float = 3.0
    jwks_cache_seconds: int = 300
    max_cached_keys: int = 16

    def __post_init__(self) -> None:
        parsed = urlparse(self.jwks_url)
        if not self.issuer or not self.audience:
            raise ValueError("issuer and audience are required")
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("JWKS URL must be an absolute HTTPS URL")
        if not self.algorithms or len(set(self.algorithms)) != len(self.algorithms):
            raise ValueError("an explicit, unique algorithm allowlist is required")
        asymmetric_algorithms = {"RS256", "RS384", "RS512", "ES256", "ES384", "ES512", "PS256", "PS384", "PS512", "EdDSA"}
        if any(not isinstance(a, str) or a not in asymmetric_algorithms for a in self.algorithms):
            raise ValueError("algorithm allowlist must contain supported asymmetric algorithms only")
        if not 0 < self.timeout_seconds <= 10:
            raise ValueError("JWKS timeout must be greater than 0 and at most 10 seconds")
        if not 1 <= self.jwks_cache_seconds <= 3600:
            raise ValueError("JWKS cache lifetime must be between 1 and 3600 seconds")
        if not 1 <= self.max_cached_keys <= 128:
            raise ValueError("max_cached_keys must be between 1 and 128")


class StaticJWKSJWTVerifier:
    """Verify signed JWTs using only configured issuer -> fixed JWKS URL mappings.

    The unverified iss is used solely to select an entry from this fixed map.
    It is never used to construct a URL or discover metadata. PyJWT then verifies
    signature, issuer, audience and temporal claims against that entry.
    """

    def __init__(
        self,
        issuer_configs: Sequence[JWKSIssuerConfig],
        *,
        jwks_client_factory: Callable[[JWKSIssuerConfig], Any] | None = None,
    ) -> None:
        if not issuer_configs:
            raise ValueError("at least one issuer configuration is required")
        self._configs = {item.issuer: item for item in issuer_configs}
        if len(self._configs) != len(issuer_configs):
            raise ValueError("issuer configurations must be unique")
        self._client_factory = jwks_client_factory or self._default_client_factory
        self._clients = {
            issuer: self._client_factory(config)
            for issuer, config in self._configs.items()
        }

    @staticmethod
    def _default_client_factory(config: JWKSIssuerConfig) -> PyJWKClient:
        return PyJWKClient(
            config.jwks_url,
            cache_jwk_set=True,
            lifespan=config.jwks_cache_seconds,
            cache_keys=True,
            max_cached_keys=config.max_cached_keys,
            timeout=config.timeout_seconds,
        )

    def verify(self, token: str) -> Mapping[str, Any]:
        if not isinstance(token, str) or not token or len(token) > 16_384:
            raise jwt.InvalidTokenError("invalid token")
        header = jwt.get_unverified_header(token)
        # Never honor token-supplied key locations or critical extensions.
        if any(name in header for name in ("jku", "x5u", "crit")):
            raise jwt.InvalidTokenError("unsupported JOSE header")
        kid = header.get("kid")
        alg = header.get("alg")
        if not isinstance(kid, str) or not kid:
            raise jwt.InvalidTokenError("missing key id")
        if not isinstance(alg, str) or not alg:
            raise jwt.InvalidAlgorithmError("missing algorithm")

        # Decode only enough to choose among preconfigured issuers. The issuer
        # is subsequently verified by jwt.decode after signature validation.
        unverified = jwt.decode(
            token,
            options={
                "verify_signature": False,
                "verify_exp": False,
                "verify_nbf": False,
                "verify_iat": False,
                "verify_aud": False,
                "verify_iss": False,
            },
            algorithms=["RS256", "RS384", "RS512", "ES256", "ES384", "ES512", "EdDSA", "PS256", "PS384", "PS512"],
        )
        issuer = unverified.get("iss")
        config = self._configs.get(issuer) if isinstance(issuer, str) else None
        if config is None:
            raise jwt.InvalidIssuerError("untrusted issuer")
        if alg not in config.algorithms:
            raise jwt.InvalidAlgorithmError("algorithm is not allowed")

        signing_key = self._clients[issuer].get_signing_key_from_jwt(token)
        # PyJWK's declared algorithm (when present) must agree with the JOSE
        # header. Pass the raw public key to decode with our config allowlist.
        key_alg = getattr(signing_key, "algorithm_name", None)
        if key_alg is not None and key_alg != alg:
            raise jwt.InvalidAlgorithmError("JWK algorithm mismatch")
        key = getattr(signing_key, "key", signing_key)
        return jwt.decode(
            token,
            key=key,
            algorithms=list(config.algorithms),
            issuer=config.issuer,
            audience=config.audience,
            options={
                "require": ["iss", "aud", "sub", "exp"],
                "verify_signature": True,
                "verify_exp": True,
                "verify_nbf": True,
                "verify_aud": True,
                "verify_iss": True,
            },
            leeway=0,
        )
