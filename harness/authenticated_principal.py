"""Fail-closed bearer-token to trusted-principal boundary.

Cryptographic JWT/JWS verification is deliberately delegated to an injected,
production verifier configured with a static issuer/JWKS trust set. This module
validates the verified claims against EIS's local issuer/audience/tenant policy.
It never decodes an unverified token or accepts tenant identity from MCP input.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Callable, Mapping, Protocol

from harness.conductor_coordinator import TrustedPrincipal


class TokenVerificationError(Exception):
    """Raised by the configured cryptographic token verifier."""


class VerifiedTokenVerifier(Protocol):
    def verify(self, token: str) -> Mapping[str, Any]:
        """Verify signature and return claims; reject unknown keys/algorithms."""


@dataclass(frozen=True)
class IssuerPolicy:
    issuer: str
    audience: str
    tenant_claim: str = "tenant_id"


class PrincipalResolutionError(PermissionError):
    """Authentication or authorization failure at the principal boundary."""


class AuthenticatedPrincipalResolver:
    """Resolve a bearer token into a coordinator TrustedPrincipal.

    The verifier must validate JWS/JWT cryptography using a static, trusted
    issuer/JWKS configuration. The resolver independently validates issuer,
    audience, time claims, subject, and the configured signed tenant claim.
    """

    def __init__(
        self,
        verifier: VerifiedTokenVerifier,
        issuer_policies: Mapping[str, IssuerPolicy],
        *,
        clock: Callable[[], float],
        leeway_seconds: int = 0,
    ) -> None:
        if not issuer_policies:
            raise ValueError("at least one trusted issuer policy is required")
        if leeway_seconds < 0 or leeway_seconds > 300:
            raise ValueError("leeway_seconds must be between 0 and 300")
        self._verifier = verifier
        self._issuer_policies = dict(issuer_policies)
        self._clock = clock
        self._leeway = leeway_seconds

        for key, policy in self._issuer_policies.items():
            if key != policy.issuer or not policy.audience or not policy.tenant_claim:
                raise ValueError("issuer policy key, issuer, audience, and tenant claim must be valid")

    @staticmethod
    def _required_string(claims: Mapping[str, Any], name: str) -> str:
        value = claims.get(name)
        if not isinstance(value, str) or not value.strip():
            raise PrincipalResolutionError("invalid bearer credential")
        return value

    def resolve_authorization(self, authorization: str | None) -> TrustedPrincipal:
        if not isinstance(authorization, str):
            raise PrincipalResolutionError("invalid bearer credential")
        parts = authorization.strip().split()
        if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
            raise PrincipalResolutionError("invalid bearer credential")

        try:
            claims = self._verifier.verify(parts[1])
        except Exception as exc:
            # Do not expose verifier details, token fragments, or key metadata.
            raise PrincipalResolutionError("invalid bearer credential") from exc
        if not isinstance(claims, Mapping):
            raise PrincipalResolutionError("invalid bearer credential")

        issuer = self._required_string(claims, "iss")
        policy = self._issuer_policies.get(issuer)
        if policy is None:
            raise PrincipalResolutionError("invalid bearer credential")

        subject = self._required_string(claims, "sub")
        tenant_id = self._required_string(claims, policy.tenant_claim)
        audience = claims.get("aud")
        audiences = [audience] if isinstance(audience, str) else audience
        if not isinstance(audiences, list) or not all(isinstance(x, str) for x in audiences):
            raise PrincipalResolutionError("invalid bearer credential")
        if policy.audience not in audiences:
            raise PrincipalResolutionError("invalid bearer credential")

        now = self._clock()
        exp = claims.get("exp")
        nbf = claims.get("nbf", 0)
        if isinstance(exp, bool) or not isinstance(exp, (int, float)):
            raise PrincipalResolutionError("invalid bearer credential")
        if isinstance(nbf, bool) or not isinstance(nbf, (int, float)):
            raise PrincipalResolutionError("invalid bearer credential")
        if not math.isfinite(exp) or not math.isfinite(nbf) or not math.isfinite(now):
            raise PrincipalResolutionError("invalid bearer credential")
        if now >= exp + self._leeway or now + self._leeway < nbf:
            raise PrincipalResolutionError("invalid bearer credential")

        # authenticated=True is constructed only after verifier + claim checks.
        return TrustedPrincipal(issuer=issuer, subject=subject, tenant_id=tenant_id, authenticated=True)
