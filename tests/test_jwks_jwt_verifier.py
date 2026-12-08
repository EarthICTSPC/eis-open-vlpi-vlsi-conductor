import unittest
import time

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt import PyJWK

from harness.jwks_jwt_verifier import JWKSIssuerConfig, StaticJWKSJWTVerifier
from harness.authenticated_principal import AuthenticatedPrincipalResolver, IssuerPolicy
from harness.conductor_coordinator import TrustedPrincipal

ISSUER = "https://issuer.example.test/"
AUDIENCE = "eis-conductor"
NOW = int(time.time())


class StaticTestJWKSClient:
    def __init__(self, signing_key):
        self.signing_key = signing_key

    def get_signing_key_from_jwt(self, token):
        header = jwt.get_unverified_header(token)
        if header.get("kid") != "test-key":
            raise jwt.exceptions.PyJWKClientError("unknown kid")
        return self.signing_key


class CryptographicVerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.public_jwk = jwt.algorithms.RSAAlgorithm.to_jwk(cls.private_key.public_key(), as_dict=True)
        cls.public_jwk.update({"kid": "test-key", "use": "sig", "alg": "RS256"})
        cls.pyjwk = PyJWK.from_dict(cls.public_jwk)

    def setUp(self):
        config = JWKSIssuerConfig(
            issuer=ISSUER,
            audience=AUDIENCE,
            jwks_url="https://issuer.example.test/.well-known/jwks.json",
            algorithms=("RS256",),
        )
        self.verifier = StaticJWKSJWTVerifier(
            [config],
            jwks_client_factory=lambda _: StaticTestJWKSClient(self.pyjwk),
        )

    def token(self, **overrides):
        claims = {
            "iss": ISSUER,
            "sub": "operator-17",
            "aud": AUDIENCE,
            "tenant_id": "tenant-blue",
            "exp": NOW + 600,
            "nbf": NOW - 10,
        }
        claims.update(overrides)
        return jwt.encode(claims, self.private_key, algorithm="RS256", headers={"kid": "test-key"})

    def test_valid_locally_signed_token_verifies_cryptographically(self):
        claims = self.verifier.verify(self.token())
        self.assertEqual(claims["sub"], "operator-17")
        self.assertEqual(claims["tenant_id"], "tenant-blue")

    def test_modified_payload_or_signature_is_rejected(self):
        token = self.token()
        parts = token.split(".")
        parts[1] = parts[1][:-1] + ("A" if parts[1][-1] != "A" else "B")
        with self.assertRaises(jwt.InvalidTokenError):
            self.verifier.verify(".".join(parts))

    def test_wrong_signing_key_is_rejected(self):
        other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        token = jwt.encode(
            {"iss": ISSUER, "sub": "x", "aud": AUDIENCE, "exp": NOW + 60},
            other,
            algorithm="RS256",
            headers={"kid": "test-key"},
        )
        with self.assertRaises(jwt.InvalidTokenError):
            self.verifier.verify(token)

    def test_disallowed_algorithm_is_rejected(self):
        token = jwt.encode(
            {"iss": ISSUER, "sub": "x", "aud": AUDIENCE, "exp": NOW + 60},
            self.private_key,
            algorithm="RS384",
            headers={"kid": "test-key"},
        )
        with self.assertRaises(jwt.InvalidAlgorithmError):
            self.verifier.verify(token)

    def test_unknown_kid_is_rejected(self):
        token = jwt.encode(
            {"iss": ISSUER, "sub": "x", "aud": AUDIENCE, "exp": NOW + 60},
            self.private_key,
            algorithm="RS256",
            headers={"kid": "unknown"},
        )
        with self.assertRaises(jwt.exceptions.PyJWKClientError):
            self.verifier.verify(token)

    def test_untrusted_issuer_is_rejected_without_network_lookup(self):
        token = jwt.encode(
            {"iss": "https://attacker.invalid/", "sub": "x", "aud": AUDIENCE, "exp": NOW + 60},
            self.private_key,
            algorithm="RS256",
            headers={"kid": "test-key"},
        )
        with self.assertRaises(jwt.InvalidIssuerError):
            self.verifier.verify(token)

    def test_wrong_audience_is_rejected(self):
        with self.assertRaises(jwt.InvalidAudienceError):
            self.verifier.verify(self.token(aud="other-service"))

    def test_expiry_and_not_before_are_enforced(self):
        with self.assertRaises(jwt.ExpiredSignatureError):
            self.verifier.verify(self.token(exp=NOW - 1))
        with self.assertRaises(jwt.ImmatureSignatureError):
            self.verifier.verify(self.token(nbf=NOW + 60))

    def test_token_controlled_key_urls_are_rejected(self):
        token = jwt.encode(
            {"iss": ISSUER, "sub": "x", "aud": AUDIENCE, "exp": NOW + 60},
            self.private_key,
            algorithm="RS256",
            headers={"kid": "test-key", "jku": "https://attacker.invalid/jwks.json"},
        )
        with self.assertRaises(jwt.InvalidTokenError):
            self.verifier.verify(token)

    def test_verified_token_resolves_to_trusted_principal(self):
        resolver = AuthenticatedPrincipalResolver(
            self.verifier,
            {ISSUER: IssuerPolicy(ISSUER, AUDIENCE)},
            clock=lambda: NOW,
        )
        principal = resolver.resolve_authorization("Bearer " + self.token())
        self.assertEqual(principal, TrustedPrincipal(ISSUER, "operator-17", "tenant-blue", authenticated=True))

    def test_configuration_requires_https_and_explicit_algorithms(self):
        with self.assertRaises(ValueError):
            JWKSIssuerConfig(ISSUER, AUDIENCE, "http://issuer.test/jwks", ("RS256",))
        with self.assertRaises(ValueError):
            JWKSIssuerConfig(ISSUER, AUDIENCE, "https://issuer.test/jwks", ())
        with self.assertRaises(ValueError):
            JWKSIssuerConfig(ISSUER, AUDIENCE, "https://issuer.test/jwks", ("HS256",))


if __name__ == "__main__":
    unittest.main()
