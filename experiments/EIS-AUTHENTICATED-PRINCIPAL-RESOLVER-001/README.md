# EIS Authenticated Principal Resolver — Design Gate 001

**Status:** cryptographic verifier prototype; test evidence pending CI  
**Branch:** `eis-authenticated-principal-resolver-001`  
**Parent baseline:** `eis-mcp-scheduler-coordinator-001`  
**Scope:** establish a fail-closed identity boundary before network-facing MCP integration.

## Decision

The MCP request body MUST NOT establish `tenant_id`, operator identity, or authorization. A bearer credential is resolved by a trusted authentication boundary into the coordinator's `TrustedPrincipal`. Only that resolver may construct an authenticated principal for network-facing use.

The resolver is deliberately separate from `ConductorCoordinator`, the scheduler, and the MCP transport. This branch does not wire the resolver into the MCP server.

## Trust flow

```text
MCP transport request
    |
    | Authorization: Bearer <opaque-token>
    v
AuthenticatedPrincipalResolver
    |
    | static issuer/JWKS verifier (injected)
    | signature / algorithm / key validation
    | issuer + audience + exp + nbf + subject + tenant claim
    v
TrustedPrincipal(issuer, subject, tenant_id, authenticated=True)
    |
    v
ConductorCoordinator.submit_workload(...)
```

## Security contract

1. **Static trust roots:** the cryptographic verifier MUST use an operator-configured issuer/JWKS trust set. Never fetch keys from an untrusted `iss`, `jku`, `x5u`, or arbitrary URL supplied by the token.
2. **Cryptography:** verifier MUST validate the JWS signature and enforce an explicit algorithm allowlist per issuer; reject `none`, algorithm/key confusion, unknown `kid`, malformed tokens, and invalid signatures. It MUST NOT treat decoded JWT claims as verified claims.
3. **Claims:** resolver independently enforces configured issuer, audience, non-empty subject, configured signed tenant claim, numeric `exp`, and numeric `nbf` (when absent, not-before defaults to zero).
4. **Time:** expiration and not-before are checked against an injected clock. Leeway is bounded to 0–300 seconds and defaults to zero.
5. **Tenant binding:** tenant identity comes only from the configured claim in the verified token. No request-body or query-string tenant override is accepted.
6. **Fail closed:** malformed/missing credentials, verifier failures, unknown issuers, audience mismatch, invalid times, and missing identity claims produce a generic authentication failure. Tokens and verifier internals are not included in errors or logs.
7. **No ambient identity:** do not infer tenant from IP address, MCP session ID, client-provided metadata, email domain, or an unverified claim.
8. **No authorization conflation:** authentication establishes who the principal is and its trusted tenant binding. Workload permission, resource profile, paid-work approval, and budget remain separate policy decisions.

## Implementation boundary

`harness/authenticated_principal.py` implements header parsing and verified-claim policy. `harness/jwks_jwt_verifier.py` now supplies a provider-neutral PyJWT verifier with a static issuer-to-JWKS configuration, explicit algorithm allowlists, HTTPS-only JWKS URLs, bounded timeout/cache settings, and rejection of token-supplied `jku`, `x5u`, and `crit` headers. The configured JWKS URL is never derived from token contents. No OIDC discovery is performed.

**Important:** the branch now includes a real cryptographic verifier implementation, but only locally generated RSA-signed tokens and an in-memory JWKS test seam are exercised. This is not live-provider integration or production security certification. Live JWKS transport, TLS trust, operational key rotation under a real issuer, revocation, deployment configuration, and security review remain outstanding. The resolver policy tests still use a fake verifier and are not themselves cryptographic evidence.

## Tests

The unit tests cover:
- valid bearer resolution and case-insensitive scheme handling;
- malformed/missing/non-bearer credentials;
- verifier failure and non-disclosure of verifier details;
- issuer and audience enforcement;
- subject and tenant claim validation;
- expiration and not-before boundaries, including bounded leeway;
- boolean/missing time claim rejection;
- passing the resolved principal to the coordinator and rejecting a caller-forged mapping;
- invalid resolver configuration.

## Acceptance gate

- [ ] Python resolver and cryptographic verifier tests pass in CI.
- [ ] Existing scheduler and coordinator tests remain green.
- [ ] Security review selects and configures a production verifier with pinned issuer trust, explicit algorithms, static JWKS source, key rotation behavior, and bounded network/cache behavior.
- [ ] Local signed-token tests validate signature, wrong-key rejection, wrong-algorithm rejection, unknown-key rejection, issuer/audience rejection, expiry/not-before, and token-controlled key URL rejection.\n- [ ] Live-provider integration tests validate JWKS refresh and key rotation after an issuer is selected and configured.
- [ ] Only after those conditions: define MCP transport authentication binding and wire resolver output to coordinator.

## Explicit non-claims

No live OAuth/OIDC provider integration, production JWKS availability/rotation validation, token revocation, session binding, rate limiting, authorization policy, MCP transport integration, distributed identity propagation, or production security certification is established by this branch.
