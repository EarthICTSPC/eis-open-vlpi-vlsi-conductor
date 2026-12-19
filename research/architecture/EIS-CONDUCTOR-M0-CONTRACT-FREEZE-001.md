# EIS Conductor M0 Contract Freeze — Acceptance Record

**Status:** Candidate contract set; M0 NOT ACCEPTED  
**Version:** 0.1.0  
**Schema candidate:** `EIS-CONDUCTOR-ENVELOPE-CONTRACTS-1.0.0`  
**Branch:** `research/eis-conductor-m0-contract-freeze-001`  
**Parent:** `research/eis-conductor-internal-architecture-001`

## 1. Scope

This change begins M0 from `EIS-CONDUCTOR-INTERNAL-ARCHITECTURE-001`. It defines a single versioned JSON Schema bundle with seven definitions:

- TaskEnvelope
- ResultEnvelope
- EventEnvelope
- ArtifactRef
- CustodyReceipt
- VerifierReport
- HOTLDecision

The schema is a structural contract candidate. It does not establish semantic validity, authorization, cryptographic validity, evidence truth, or service implementation.

## 2. Initial fixture coverage

| Contract | Positive fixture | Negative fixture | Coverage |
|---|---|---|---|
| TaskEnvelope | `task-valid.json` | `task-invalid-unknown-property.json` | Initial structural pair |
| ResultEnvelope | `result-valid.json` | `result-invalid-missing-nonce.json` | Initial structural pair |
| EventEnvelope | `event-valid.json` | `event-invalid-sequence-zero.json` | Initial structural pair |
| ArtifactRef | Not yet supplied | Not yet supplied | Gap |
| CustodyReceipt | Not yet supplied | Not yet supplied | Gap |
| VerifierReport | Not yet supplied | Not yet supplied | Gap |
| HOTLDecision | Not yet supplied | Not yet supplied | Gap |

All seven definitions now have positive and negative fixtures (14 fixtures total). A repository validator script and GitHub Actions workflow have been added: `scripts/conductor/validate_m0_envelope_fixtures.py` and `.github/workflows/eis-conductor-m0-envelope-schema-001.yml`. The workflow pins `jsonschema==4.24.0`, checks the schema against Draft 2020-12, and enables `FormatChecker` for date-time fields. **The workflow has not yet been observed passing.** Fixture filenames express expected outcomes, not observed results. M0 remains open until CI passes and semantic/canonicalization gates are addressed.

## 3. Required semantic checks outside JSON Schema

The following conditions cannot be established by the structural schema alone. A deterministic semantic checker must implement them before M0 can be accepted.

| ID | Invariant | Required result when violated |
|---|---|---|
| M0-SEM-001 | Result task ID, attempt ID and nonce exactly match the issued Task and active lease | REJECT |
| M0-SEM-002 | Result input digests equal the authorized input artifact digest set | REJECT |
| M0-SEM-003 | Artifact content ID resolves to immutable bytes whose observed size and SHA-256 match | REJECT on mismatch; INCONCLUSIVE if unavailable |
| M0-SEM-004 | Event sequence is contiguous and previous-event digest links to the exact prior event | Halt replay and quarantine affected stream |
| M0-SEM-005 | Event digest recomputes over the specified canonical event representation | REJECT / halt replay |
| M0-SEM-006 | Custody VERIFIED requires expected and observed digest and size equality, verifier identity and timestamp | REJECT on mismatch; INCONCLUSIVE if not evaluated |
| M0-SEM-007 | Verifier report signature validates under an active, pinned key and approved algorithm | REJECT on invalid signature; INCONCLUSIVE if key service unavailable |
| M0-SEM-008 | Verifier report binds exact task, attempt, nonce, contract, toolchain and input artifact digests | REJECT on mismatch |
| M0-SEM-009 | Each required obligation appears exactly once and matches its pinned statement signature | REJECT on mismatch/duplicate; INCONCLUSIVE if missing |
| M0-SEM-010 | Axiom audit enforces the pinned policy, including prohibition of sorryAx where required | REJECT on prohibited dependency |
| M0-SEM-011 | HOTL decision scope, contract, policy and evidence snapshot match the requested transition | REJECT on scope mismatch |
| M0-SEM-012 | HOTL approval is current at the transition and has not been revoked | Block progression |
| M0-SEM-013 | HOTL expiry is later than decision time and uses a valid UTC timestamp | REJECT |
| M0-SEM-014 | Authorization is valid for exact action, stage, embodiment, tenant, version and cost class | Block or REJECT according to policy |
| M0-SEM-015 | Unknown schema versions and unknown enum values fail closed | REJECT |

## 4. Canonicalization and digest profile — unresolved

The schema deliberately does not define a canonical byte representation. Before signing or hashing envelopes, select and pin:
- JSON canonicalization profile and version;
- UTF-8 and Unicode normalization policy;
- numeric serialization and prohibition/handling of non-finite numbers;
- treatment of omitted properties versus explicit null;
- whether signatures cover the full report envelope or a detached payload;
- domain separation and digest labels for event, artifact, report and policy objects.

Until that profile is approved, digest fields in fixtures are syntactic placeholders and must not be interpreted as valid computed digests or signatures.

## 5. M0 completion gate

M0 may be marked ACCEPT only when all of the following are true:

1. All seven definitions have positive and negative fixtures, including malformed nested objects and unknown properties.
2. A pinned JSON Schema 2020-12 validator is run in CI and its version is recorded.
3. Every fixture's observed result matches its expected result.
4. Date/time format validation is explicitly enabled and tested.
5. Semantic invariants M0-SEM-001 through M0-SEM-015 have executable tests or are explicitly assigned to a later milestone with a documented non-acceptance reason. The core identity, custody, signature, and scope checks must not be deferred past M0.
6. Canonicalization and digest profile is approved and pinned before any signature or digest is treated as authoritative.
7. The schema bundle and fixture set are content-hashed and linked from the acceptance record.

Until then, status remains **CANDIDATE / NOT ACCEPTED**. No service should treat these schemas as a release authority.

## 6. Governance boundary

This M0 work is contract and fixture design only. It does not implement the Conductor, run Lean verification, create or use signing keys, run paid simulation, access VRT/REDS4 source or assets, contact foundries, select hardware/topology, fabricate, measure, submit a package, or authorize release. All PRs remain draft/unmerged unless the human owner separately approves integration.
\n## 7. Current implementation evidence\n\n- Added eight fixtures for the four previously uncovered definitions; the original six fixtures remain unchanged.\n- Added a deterministic Python fixture runner using `Draft202012Validator` and `FormatChecker`.\n- Added a GitHub Actions workflow scoped to changes in the schema, fixtures, validator and workflow.\n- No validator result is claimed until the Actions run for the resulting branch head completes successfully.\n- The `VerifierReport` positive fixture contains a placeholder signature string. Structural validity is not cryptographic validity; no signing key or signature verification was performed.\n- `HOTLDecision` structural timestamp validity does not prove expiry ordering, revocation state or current scope authorization. Those remain semantic checks.\n