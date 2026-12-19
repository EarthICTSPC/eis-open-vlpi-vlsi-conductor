# EIS-MACHINE-VERDICT-ADVERSARIAL-MATRIX-001

**Status:** Draft specification; synthetic-only; not an implementation or security qualification.  
**Parent contract:** `EIS-MACHINE-VERDICT-CONTRACT-001` (PR #153).  
**Scope:** Define adversarial mutations and deterministic expected outcomes before executable tests are written.

## 1. Decision vocabulary

- **REJECT** — affirmative evidence of invalidity, contradiction, unauthorized identity, tampering, replay, or policy violation.
- **INCONCLUSIVE** — required evidence or trusted service is unavailable, incomplete, stale in a way that prevents safe evaluation, or cannot be authenticated.
- **ACCEPT** — permitted only when every required authenticated check passes against the same immutable evidence snapshot and pinned policy/contract. No row in this matrix treats schema validity or synthetic fixture values as sufficient for a production ACCEPT.

A failed cryptographic verification is REJECT when the verifier has the required key material and a well-formed signature to evaluate. Missing key registry, unavailable crypto provider, or unavailable trust service is INCONCLUSIVE. Do not collapse these cases.

## 2. Adversarial matrix

| ID | Forgery / fault injection | Required trusted observation | Expected outcome | Reason code / notes |
|---|---|---|---|---|
| MV-001 | Worker inserts `outcome: ACCEPT` or a forged verdict into ResultEnvelope | Worker-result schema and evaluator input projection | REJECT | `WORKER_VERDICT_FIELD_FORBIDDEN`; evaluator must never consume worker verdict claims |
| MV-002 | Random or altered verdict signature | Authenticated key registry, canonical bytes, signature verifier | REJECT | `VERDICT_SIGNATURE_INVALID` |
| MV-003 | Signature key ID absent from authenticated registry | Registry snapshot available and complete | REJECT | `SIGNING_KEY_NOT_TRUSTED` |
| MV-004 | Trust registry unavailable or snapshot cannot be authenticated | Registry service health and checkpoint proof | INCONCLUSIVE | `TRUST_REGISTRY_UNAVAILABLE` |
| MV-005 | Matched-but-fake expected/observed import-cone digests (both attacker-chosen) | Independently fetched immutable import artifacts; recomputed canonical cone digest; trusted build provenance | REJECT if recomputation differs or artifacts are untrusted; INCONCLUSIVE if source bytes/provenance unavailable | `IMPORT_CONE_DIGEST_MISMATCH` / `IMPORT_CONE_EVIDENCE_UNAVAILABLE`; equality of two JSON strings is never evidence |
| MV-006 | `sorryAx` appears in kernel-extracted axiom inventory | Kernel replay and independently extracted axiom inventory | REJECT | `FORBIDDEN_SORRY_AX` |
| MV-007 | Worker omits `sorryAx` from its self-reported axiom list | Ignore worker list; derive inventory from trusted replay | Determined by trusted inventory; REJECT if present | `WORKER_AXIOM_CLAIM_IGNORED` is audit metadata, not itself a verdict |
| MV-008 | Non-allowlisted axiom appears | Pinned allowlist plus trusted kernel-derived inventory | REJECT | `AXIOM_POLICY_VIOLATION` |
| MV-009 | Axiom extraction or kernel replay tool unavailable / times out | Pinned verifier availability and bounded execution record | INCONCLUSIVE | `KERNEL_REPLAY_UNAVAILABLE` |
| MV-010 | Previously accepted nonce/report replayed for a new attempt or second verdict | Authenticated nonce ledger, attempt binding, accepted-report binding | REJECT | `NONCE_REPLAY` |
| MV-011 | Nonce already CLAIMED by a different report digest | Linearizable nonce state and report digest | REJECT | `NONCE_REPORT_CONFLICT` |
| MV-012 | Nonce state service unavailable or ledger state cannot be authenticated | Nonce ledger checkpoint and service health | INCONCLUSIVE | `NONCE_STATE_UNAVAILABLE` |
| MV-013 | Required input omitted, extra input injected, role/digest/size mismatch | Contract input manifest and independently verified custody receipts | REJECT | `INPUT_MULTIPLICITY_OR_BINDING_MISMATCH` |
| MV-014 | Duplicate UNIQUE role/input binding | Contract multiplicity policy and canonical input multiset | REJECT | `UNIQUE_INPUT_DUPLICATED` |
| MV-015 | CONTRACT_MULTISET multiplicity changed but set of distinct digests unchanged | Multiplicity-preserving multiset comparison | REJECT | `INPUT_MULTISET_DRIFT` |
| MV-016 | Input bytes or custody receipt unavailable | Content-addressed store and custody service | INCONCLUSIVE | `INPUT_CUSTODY_UNAVAILABLE` |
| MV-017 | Revocation head is ahead of applied revocation sequence | Authenticated revocation head and applied-state checkpoint | INCONCLUSIVE | `REVOCATION_STATE_NOT_CAUGHT_UP`; fail closed, do not evaluate against stale trust |
| MV-018 | Signing key/artifact is confirmed revoked at the relevant ledger sequence | Authenticated revocation event and ledger ordering | REJECT | `SIGNING_KEY_REVOKED` / `ARTIFACT_REVOKED` |
| MV-019 | Revocation service/checkpoint cannot be authenticated | Trust-service availability | INCONCLUSIVE | `REVOCATION_EVIDENCE_UNAVAILABLE` |
| MV-020 | Verdict cites checkpoint older than required evidence/revocation state | Authenticated checkpoint sequence and event ordering | REJECT if demonstrably stale/rollback; INCONCLUSIVE if freshness cannot be established | `STALE_CHECKPOINT` / `CHECKPOINT_FRESHNESS_UNKNOWN` |
| MV-021 | Checkpoint digest mismatch against independently verified checkpoint | Signed checkpoint plus external anchor proof | REJECT | `CHECKPOINT_DIGEST_MISMATCH` |
| MV-022 | External anchor service/receipt unavailable | Independent anchor verifier | INCONCLUSIVE | `EXTERNAL_ANCHOR_UNAVAILABLE` |
| MV-023 | Required `jsonschema` package or pinned schema validator missing | Pinned verifier environment manifest and execution result | INCONCLUSIVE | `SCHEMA_VALIDATOR_UNAVAILABLE`; never skip validation and continue |
| MV-024 | Schema validator runs but document violates schema | Pinned schema digest and validator result | REJECT | `SCHEMA_VIOLATION` |
| MV-025 | Validator version differs from pinned toolchain | Toolchain manifest and actual environment attestation | REJECT if mismatch is proven; INCONCLUSIVE if attestation unavailable | `TOOLCHAIN_BINDING_MISMATCH` / `TOOLCHAIN_ATTESTATION_UNAVAILABLE` |
| MV-026 | Duplicate JSON keys or alternate canonical encodings create parser ambiguity | Strict parser and RFC 8785 canonicalization implementation | REJECT | `NON_CANONICAL_OR_AMBIGUOUS_PAYLOAD` |
| MV-027 | Verdict signature does not cover evidence digest, policy, contract, or ledger sequence | Canonical signed payload definition and signature verification | REJECT | `VERDICT_SIGNATURE_SCOPE_INCOMPLETE` |
| MV-028 | HOTL receipt has wrong scope, evidence digest, approver identity, or expired sequence | Independent HOTL identity/authorization service and ledger sequence | REJECT promotion; machine verdict remains separately recorded | `HOTL_AUTHORIZATION_INVALID` |
| MV-029 | HOTL identity/authorization service unavailable | Trusted identity and authorization evidence | INCONCLUSIVE promotion state / PENDING | `HOTL_AUTHORIZATION_UNAVAILABLE` |
| MV-030 | Synthetic fixture claims real custody, production signer, or production ACCEPT | Fixture provenance and scope policy | REJECT | `SYNTHETIC_SCOPE_ESCALATION` |

## 3. Required invariants

1. **No caller authority:** evaluator expectations, key state, nonce state, revocation state, checkpoint state, and policy are obtained from authenticated services or immutable pinned artifacts—not caller-provided snapshot claims.
2. **Evidence identity:** all checks bind to one immutable evidence snapshot digest, one contract digest, one policy digest, one task/attempt identity, and one ledger ordering.
3. **Independent recomputation:** import-cone, artifact, custody, checkpoint, and axiom evidence must be recomputed or verified by trusted components. Digest-shaped strings and matched pairs are not proof.
4. **Fail closed without misclassification:** demonstrated tampering/contradiction is REJECT; missing evidence or unavailable verifier infrastructure is INCONCLUSIVE.
5. **No silent degradation:** missing validator, unavailable crypto, missing key state, replay timeout, or unanchored checkpoint cannot be bypassed.
6. **HOTL is not machine verdict:** human approval controls promotion separately and cannot rewrite ACCEPT/REJECT/INCONCLUSIVE.
7. **Synthetic boundary:** synthetic fixtures may test decision logic only. They do not establish custody, signature validity, kernel correctness, trust registry integrity, external anchoring, or production identity.

## 4. Executable test plan (future, separately reviewed)

Implement tests in layers, without connecting them to a production acceptance gate:

- **Layer A — structural:** schema-valid baseline, forbidden fields, duplicate keys, malformed digests, unknown properties.
- **Layer B — pure decision function:** identity mismatch, input multiset drift, duplicate roles/check IDs, missing required checks, failure taxonomy.
- **Layer C — cryptographic test doubles:** valid/invalid signature, key lookup absent, revoked key, canonicalization mutation. Clearly label test doubles as non-production.
- **Layer D — ledger model:** nonce lifecycle, replay, conflicting report binding, checkpoint rollback, unapplied revocation head, external-anchor omission.
- **Layer E — kernel evidence model:** forged matched digests, import-cone recomputation mismatch, `sorryAx`, non-allowlisted axiom, missing replay dependency.
- **Layer F — HOTL separation:** scope mismatch, expired approval, wrong evidence digest, unavailable identity provider, no approval despite machine ACCEPT.

Every test must assert both outcome and reason code. Add metamorphic tests proving that changing any bound digest, identity, sequence, multiplicity, policy, or contract invalidates the previous verdict binding.

## 5. Open design questions before executable tests

- Define the exact signed payload and domain-separation prefix for MachineVerdictRecord.
- Specify ledger consistency model and how a verifier proves a snapshot is complete through sequence N.
- Define nonce state transitions and atomicity under concurrent submissions.
- Define what makes an import-cone digest canonical across Lean/Lake/toolchain versions.
- Define exact kernel replay artifact format and axiom extraction source.
- Define external checkpoint anchoring mechanism and retention/independent custody.
- Define whether missing `jsonschema` is an infrastructure fault in every deployment profile or whether the trusted validator is a different pinned component.
- Define deterministic precedence when multiple failure classes coexist. Recommended: integrity/policy violations dominate; otherwise infrastructure/evidence gaps yield INCONCLUSIVE.

## 6. Non-goals and authorization boundary

This document does not implement an evaluator, signer, ledger, trust registry, crypto service, kernel checker, or production HOTL service. It does not qualify a security boundary or authorize integration with the Conductor gate. No VRT/REDS4/customer/foundry data, paid compute, external service credentials, fabrication, or measurement are involved. PR remains draft and unmerged pending human review.
