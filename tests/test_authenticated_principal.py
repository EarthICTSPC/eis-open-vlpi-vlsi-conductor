import unittest

from harness.authenticated_principal import (
    AuthenticatedPrincipalResolver,
    IssuerPolicy,
    PrincipalResolutionError,
)
from harness.conductor_coordinator import ConductorCoordinator, TrustedPrincipal
from harness.runtime_scheduler import RuntimeScheduler

NOW = 1_800_000_000
ISSUER = "https://identity.example.test/"
AUDIENCE = "eis-conductor"


class FakeVerifiedTokenVerifier:
    """Test seam only; this is not a cryptographic verifier."""

    def __init__(self, tokens=None):
        self.tokens = tokens or {}
        self.calls = []

    def verify(self, token):
        self.calls.append(token)
        value = self.tokens.get(token)
        if isinstance(value, Exception):
            raise value
        if value is None:
            raise ValueError("unknown test token")
        return value


def claims(**overrides):
    value = {
        "iss": ISSUER,
        "sub": "operator-17",
        "aud": AUDIENCE,
        "tenant_id": "tenant-blue",
        "exp": NOW + 600,
        "nbf": NOW - 10,
    }
    value.update(overrides)
    return value


class AuthenticatedPrincipalResolverTests(unittest.TestCase):
    def make(self, tokens=None, *, leeway=0):
        verifier = FakeVerifiedTokenVerifier(tokens or {"valid": claims()})
        resolver = AuthenticatedPrincipalResolver(
            verifier,
            {ISSUER: IssuerPolicy(ISSUER, AUDIENCE)},
            clock=lambda: NOW,
            leeway_seconds=leeway,
        )
        return resolver, verifier

    def test_valid_bearer_resolves_to_trusted_principal(self):
        resolver, verifier = self.make()
        principal = resolver.resolve_authorization("Bearer valid")
        self.assertEqual(
            principal,
            TrustedPrincipal(ISSUER, "operator-17", "tenant-blue", authenticated=True),
        )
        self.assertEqual(verifier.calls, ["valid"])

    def test_bearer_scheme_is_case_insensitive_and_whitespace_tolerant(self):
        resolver, _ = self.make()
        principal = resolver.resolve_authorization("  bEaReR   valid  ")
        self.assertEqual(principal.tenant_id, "tenant-blue")

    def test_missing_malformed_or_non_bearer_header_fails_closed(self):
        resolver, verifier = self.make()
        for header in (None, "", "Basic valid", "Bearer", "Bearer one two", "valid"):
            with self.subTest(header=header):
                with self.assertRaises(PrincipalResolutionError):
                    resolver.resolve_authorization(header)
        self.assertEqual(verifier.calls, [])

    def test_verifier_failure_fails_closed_without_leaking_detail(self):
        resolver, _ = self.make({"bad": RuntimeError("sensitive verifier detail")})
        with self.assertRaisesRegex(PrincipalResolutionError, "^invalid bearer credential$"):
            resolver.resolve_authorization("Bearer bad")

    def test_untrusted_issuer_rejected(self):
        resolver, _ = self.make({"wrong-issuer": claims(iss="https://attacker.invalid/")})
        with self.assertRaises(PrincipalResolutionError):
            resolver.resolve_authorization("Bearer wrong-issuer")

    def test_wrong_audience_rejected(self):
        resolver, _ = self.make({"wrong-aud": claims(aud="other-service")})
        with self.assertRaises(PrincipalResolutionError):
            resolver.resolve_authorization("Bearer wrong-aud")

    def test_audience_array_may_include_configured_audience(self):
        resolver, _ = self.make({"multi-aud": claims(aud=["other", AUDIENCE])})
        self.assertEqual(resolver.resolve_authorization("Bearer multi-aud").tenant_id, "tenant-blue")

    def test_missing_or_invalid_subject_and_tenant_rejected(self):
        cases = {
            "missing-sub": claims(sub=None),
            "empty-sub": claims(sub="  "),
            "missing-tenant": claims(tenant_id=None),
            "empty-tenant": claims(tenant_id=""),
            "nonstring-tenant": claims(tenant_id=["tenant-blue"]),
        }
        resolver, _ = self.make(cases)
        for token in cases:
            with self.subTest(token=token), self.assertRaises(PrincipalResolutionError):
                resolver.resolve_authorization(f"Bearer {token}")

    def test_expiration_is_enforced(self):
        resolver, _ = self.make({"expired": claims(exp=NOW)})
        with self.assertRaises(PrincipalResolutionError):
            resolver.resolve_authorization("Bearer expired")

    def test_not_before_is_enforced(self):
        resolver, _ = self.make({"future": claims(nbf=NOW + 1)})
        with self.assertRaises(PrincipalResolutionError):
            resolver.resolve_authorization("Bearer future")

    def test_bounded_clock_leeway_is_applied(self):
        resolver, _ = self.make({"near-expiry": claims(exp=NOW - 5)}, leeway=10)
        self.assertEqual(resolver.resolve_authorization("Bearer near-expiry").subject, "operator-17")

    def test_boolean_and_missing_time_claims_are_rejected(self):
        cases = {
            "boolean-exp": claims(exp=True),
            "missing-exp": claims(exp=None),
            "boolean-nbf": claims(nbf=False),
            "nan-exp": claims(exp=float("nan")),
            "infinite-nbf": claims(nbf=float("inf")),
        }
        resolver, _ = self.make(cases)
        for token in cases:
            with self.subTest(token=token), self.assertRaises(PrincipalResolutionError):
                resolver.resolve_authorization(f"Bearer {token}")

    def test_untrusted_claims_cannot_be_passed_as_principal(self):
        resolver, _ = self.make()
        principal = resolver.resolve_authorization("Bearer valid")
        scheduler = RuntimeScheduler(
            max_queued=2, max_queued_per_tenant=2, tenant_weights={"tenant-blue": 1}
        )
        coordinator = ConductorCoordinator(scheduler)
        job = coordinator.submit_workload(
            "sha256:" + "a" * 64, "validation", "auth-test", principal=principal
        )
        self.assertEqual(job["tenant_id"], "tenant-blue")
        with self.assertRaises(PermissionError):
            coordinator.submit_workload(
                "sha256:" + "b" * 64, "validation", "forged", principal={"tenant_id": "attacker"}
            )

    def test_empty_issuer_configuration_rejected(self):
        with self.assertRaises(ValueError):
            AuthenticatedPrincipalResolver(FakeVerifiedTokenVerifier(), {}, clock=lambda: NOW)

    def test_excessive_leeway_rejected(self):
        with self.assertRaises(ValueError):
            AuthenticatedPrincipalResolver(
                FakeVerifiedTokenVerifier(),
                {ISSUER: IssuerPolicy(ISSUER, AUDIENCE)},
                clock=lambda: NOW,
                leeway_seconds=301,
            )


if __name__ == "__main__":
    unittest.main()
