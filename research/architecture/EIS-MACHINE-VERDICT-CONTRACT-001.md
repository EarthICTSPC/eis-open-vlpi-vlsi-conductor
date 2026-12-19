# EIS-MACHINE-VERDICT-CONTRACT-001

**Status:** Draft contract; schema and synthetic fixture only  
**Version:** 0.1.0  
**Related work:** PR #151 (trust-boundary refinement); PR #152 (synthetic regression harness)  
**Implementation status:** No production ledger, signer, verifier, evaluator, or HOTL authorization is implemented here  
**Authority:** Earth ICT, SPC human owner retains policy, approval, and merge authority

## 1. Purpose

Define the authority boundary and wire contract for a Conductor-generated `MachineVerdictRecord` backed by authenticated ledger state. This contract is intended to precede an adversarial forgery matrix. It addresses the authority inversion identified in PR #151: worker-supplied claims are diagnostic input only and are never the source of a machine verdict.

The schema validates structure only. It does not authenticate signatures, prove that a ledger snapshot is genuine, establish custody, replay Lean proofs, or authorize progress.

## 2. Authority model

1. A worker may submit a `WorkerResult`, candidate artifact references, and claims. These are untrusted.
2. Independent trusted adapters produce evidence receipts. A receipt is not trusted merely because it has a digest or says PASS.
3. The ledger service authenticates and sequences accepted events, maintains nonce and revocation state, and exposes a checkpoint with a verifiable external anchor.
4. The Conductor evaluator obtains its evidence snapshot and expectations from authenticated ledger state and pinned contract/policy artifacts. It does not accept caller-provided expected identity, expected input bindings, trust state, or check outcomes as authoritative.
5. The evaluator deterministically emits and signs a `MachineVerdictRecord`. The record binds task, attempt, evidence snapshot, policy, contract, evaluator identity, and ledger sequence.
6. HOTL authorization is a separate gate. A machine `ACCEPT` is necessary but never sufficient for promotion.

No worker field, worker signature, exit code, or claimed success can override the evaluator's result.

## 3. Record and checkpoint sequencing

The verdict record's `ledger_sequence` identifies the append-only ledger event that records the verdict. The `ledger_evidence.checkpoint_sequence` identifies the authenticated checkpoint from which the evaluator read its inputs and trust state. For this draft, the checkpoint MUST precede the verdict event:

`checkpoint_sequence < verdict_record.ledger_sequence`

This avoids a circular definition in which a verdict is purportedly covered by a checkpoint that itself depends on that verdict. The verdict event can be included in a later checkpoint. The external anchor must authenticate the checkpoint digest and sequence; a free-form anchor string is not proof.

The evaluator MUST check that the checkpoint is current enough for the decision, that the revocation head is fully applied, and that all ledger events used by the decision are within the authenticated checkpoint. A stale, unverifiable, or incompletely applied checkpoint yields `INCONCLUSIVE`, not `ACCEPT`.

## 4. Verdict semantics

Machine outcomes are exactly:

- `ACCEPT`: every required evidence predicate is independently established, all bindings match, policy is satisfied, and no unresolved trust or infrastructure condition remains.
- `REJECT`: authenticated evidence establishes a mandatory violation, or an integrity/binding/policy violation is detected.
- `INCONCLUSIVE`: evidence is missing, unavailable, stale, unverifiable, or a required verifier/ledger operation cannot complete.

The schema's `outcome` field does not itself prove the outcome. The evaluator must derive it from authenticated evidence and the pinned policy. The signed record is an auditable result, not a substitute for replaying or independently checking the underlying decision.

Suggested reason-code families (final registry remains to be frozen): `SCHEMA_VIOLATION`, `SIGNATURE_INVALID`, `CHECKPOINT_UNVERIFIED`, `REVOCATION_NOT_APPLIED`, `KEY_REVOKED`, `NONCE_REPLAY`, `NONCE_BINDING_MISMATCH`, `INPUT_MULTISET_MISMATCH`, `CUSTODY_RECEIPT_INVALID`, `IMPORT_CONE_MISMATCH`, `SORRY_AX_PRESENT`, `AXIOM_POLICY_VIOLATION`, `KERNEL_REPLAY_FAILED`, `EVIDENCE_UNAVAILABLE`, `HOTL_PENDING`.

## 5. Signature and canonicalization

The evaluator MUST construct the signed payload from the complete verdict record excluding the `signature` object itself. It MUST use the pinned JCS (RFC 8785) canonicalization implementation and SHA-256 over the exact canonical UTF-8 bytes. `signed_payload_digest` records that digest. The signature algorithm and key ID are checked against the authenticated trust registry at the ledger sequence relevant to the decision.

Reject duplicate JSON object keys before canonicalization. Reject unknown algorithms and algorithm downgrade. The signature must cover the outcome, reason codes, task/attempt identity, evidence/policy/contract digests, evaluator identity, and ledger sequence. The key's revocation is evaluated using ledger receipt sequence, never a signer-supplied timestamp.

A syntactically valid base64 string or digest-shaped value is not a valid signature. Synthetic fixture signatures are deliberately non-authentic and must never be accepted by a production verifier.

## 6. Ledger-backed state

### 6.1 Nonce

Nonce state is explicit: `ISSUED`, `CLAIMED`, `ACCEPTED`, `REJECTED`, or `EXPIRED`. The record binds nonce to task, attempt, contract, verifier scope, input-set digest, expiry sequence, and (when established) the report digest. A boolean `consumed` is insufficient because it loses lifecycle meaning.

The evaluator checks the nonce state and exact bindings against authenticated ledger events. A replay, conflicting binding, or use after expiry is `REJECT`. Missing or unverifiable nonce history is `INCONCLUSIVE`. The nonce is consumed according to the report-acceptance lifecycle defined by the verifier contract; emitting a machine verdict does not silently reset or reuse it.

### 6.2 Revocation

The snapshot carries both revocation head and applied sequence. If `head_sequence > applied_sequence`, the evaluator cannot establish current trust state and MUST return `INCONCLUSIVE`. If the signing key or an evidence artifact is revoked at or before the applicable ledger sequence, the affected record is rejected. Revocation ordering is based on ledger sequence/receipt, not signer-controlled wall-clock fields.

### 6.3 Checkpoints and anchors

A checkpoint digest and external anchor reference are identifiers for evidence that must be independently verified. The implementation contract must define anchor protocol, signature format, retention, freshness, and independent retrieval. A string such as `anchor:...` is not sufficient. Hash chains require externally retained/anchored checkpoints to provide tamper evidence against a privileged rewrite.

## 7. Kernel and input evidence

The `kernel_evidence` object binds digests for the expected and observed import cone, extracted axiom inventory, allowed-axiom policy, replay receipt, pinned signature module, and non-vacuity receipt. The evaluator must obtain these from trusted verifier adapters and ledger receipts, not from worker claims.

- Import-cone mismatch is `REJECT` when the authenticated observed cone differs from the pinned expected cone.
- `sorryAx` presence is `REJECT`.
- Axiom inventory must be extracted independently, normalized deterministically, and checked against a pinned allowlist. Missing or unverifiable inventory is `INCONCLUSIVE`; a disallowed axiom is `REJECT`.
- Kernel replay failure is `REJECT`; unavailable replay infrastructure is `INCONCLUSIVE`.
- Non-vacuity evidence is a separate semantic trust-root obligation. A receipt digest alone does not prove that witnesses are valid or that the pinned proposition is adequate.

Input binding is a contract-defined multiset over role, digest, byte size, multiplicity policy, and custody receipt. The evaluator compares the observed authenticated multiset exactly against the expected multiset. It must preserve multiplicity; converting to a set is invalid where `CONTRACT_MULTISET` applies. Missing bytes or unavailable custody evidence is `INCONCLUSIVE`; authenticated mismatch, duplicate where `UNIQUE` is required, or tampered bytes is `REJECT`.

## 8. HOTL gate separation

The `HOTLGateRecord` is not part of the machine-verdict computation. It records a separate gate state and receipt references. Human meaning review and promotion approval require authenticated, scoped, time/sequence-bounded receipts from an authorized approver identity. A boolean `meaning_review_approved` and a free-form `approver_id` are not sufficient authorization evidence.

Promotion requires all of:
- machine outcome is `ACCEPT`;
- HOTL gate state is `APPROVED`;
- approval receipt authenticates the approver, exact scope, evidence digest, policy/contract context, and expiry/revocation state;
- no later ledger event invalidates the approval or its evidence.

A pending, denied, expired, revoked, missing, or unverifiable HOTL receipt blocks promotion. Synthetic CI never constitutes artifact custody, human meaning review, or HOTL authorization.

## 9. Synthetic fixture policy

A synthetic fixture may exercise schema and deterministic policy behavior using neutral roles such as `SYNTH_CORPUS_ARCHIVE` and `SYNTH_MODEL_WEIGHTS`. It must be labelled `SYNTHETIC_CONTRACT_FIXTURE_NOT_AUTHENTICATED_EVIDENCE`. Placeholder signatures, repeated-character digests, fake anchor references, and synthetic adapter receipts are allowed only in fixtures and must be rejected by production trust adapters.

The initial fixture in this PR intentionally has:
- machine outcome `INCONCLUSIVE` because meaning review is pending;
- HOTL state `PENDING`;
- a synthetic-only scope;
- no production custody or authorization claim.

A fixture passing JSON Schema establishes only shape conformance.

## 10. Schema limits and cross-field invariants

JSON Schema cannot establish cryptographic authenticity, trusted origin, ledger freshness, or all cross-record relationships. The semantic evaluator MUST additionally enforce:

1. `checkpoint_sequence < verdict_record.ledger_sequence`.
2. Verdict task/attempt/contract and evidence digest match the authenticated ledger-derived snapshot.
3. Signature payload digest recomputes exactly from canonical bytes; signature validates under a non-revoked key.
4. `revocation_state.head_sequence == revocation_state.applied_sequence` before a positive verdict can be considered.
5. Nonce lifecycle and all nonce bindings are valid at the relevant sequence.
6. Expected and observed input multisets match exactly under each role's multiplicity policy.
7. Import-cone, axiom, `sorryAx`, replay, signature-module and non-vacuity receipts are authenticated and policy-compliant.
8. HOTL approval is independently authenticated and bound to the exact evidence snapshot and scope before promotion.

Unknown contract versions, unsupported algorithms, duplicate keys, missing required evidence, and unverifiable trust state fail closed. The schema alone does not implement these checks.

## 11. Acceptance and non-goals

This PR is a contract draft only. It does not:
- implement a ledger, evaluator, cryptographic signer, trust registry, or external anchor;
- implement Lean wrapper generation, kernel replay, or axiom extraction;
- authenticate custody receipts or recompute artifact bytes;
- implement nonce issuance/consumption or revocation processing;
- implement HOTL identity, signature, or authorization;
- integrate with PR #152 or a Conductor acceptance gate;
- qualify production security or engineering acceptance;
- authorize paid compute, external access, fabrication, or measurement.

Next step after contract review: derive the adversarial forgery matrix and synthetic tests from the semantic invariants above. Any executable adapter, verifier, or gate integration requires a separately scoped and explicitly approved workstream.
