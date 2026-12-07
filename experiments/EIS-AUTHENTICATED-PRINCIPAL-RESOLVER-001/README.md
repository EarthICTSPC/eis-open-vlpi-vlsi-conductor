# EIS Authenticated Principal Resolver — Design Gate 001

**Status:** implementation prototype; test evidence pending CI  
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

`harness/authenticated_principal.py` implements header parsing and verified-claim policy. It defines a `VerifiedTokenVerifier` protocol so a production cryptographic implementation can be selected without coupling the coordinator to a JWT library.

**Important:** this branch does not provide cryptographic JWT/JWS verification. The verifier is an injected dependency. The unit suite uses a clearly labeled fake verifier to test resolver policy and failure behavior; it is not evidence of signature verification, JWKS rotation, TLS, revocation, or production authentication.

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

- [ ] Python resolver tests pass in CI.
- [ ] Existing scheduler and coordinator tests remain green.
- [ ] Security review selects and configures a production verifier with pinned issuer trust, explicit algorithms, static JWKS source, key rotation behavior, and bounded network/cache behavior.
- [ ] Production verifier integration tests validate real signed tokens, wrong-key rejection, wrong-algorithm rejection, unknown-key rejection, issuer/audience rejection, expiry, and key rotation.
- [ ] Only after those conditions: define MCP transport authentication binding and wire resolver output to coordinator.

## Explicit non-claims

No production cryptographic authentication, OAuth/OIDC provider integration, session binding, token revocation, rate limiting, authorization policy, MCP transport integration, distributed identity propagation, or production security certification is implemented by this branch.
