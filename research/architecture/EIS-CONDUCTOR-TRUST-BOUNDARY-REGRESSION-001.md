# EIS-CONDUCTOR-TRUST-BOUNDARY-REGRESSION-001

**Status:** Draft regression harness; synthetic fixtures only  
**Version:** 0.1.0  
**Parent:** EIS-CONDUCTOR-TRUST-BOUNDARY-REFINEMENT-001 (PR #151)  
**Implementation status:** Test prototype only; not a production verifier, Conductor service, or acceptance gate  
**Authority:** Earth ICT, SPC human owner retains policy, approval, and merge authority

## 1. Purpose

This workstream turns selected normative requirements in PR #151 into executable regression tests before any integration with a Conductor acceptance gate. It is intentionally separate from PR #151 and does not alter Track A, PR #115, Issue #117, or other implementation work.

All fixtures are synthetic. Input roles are neutral (SOURCE_A, CONFIG_B); no VRT, REDS4, user, customer, foundry, or production artifacts are represented.

## 2. Trust boundary

The submitted WorkerResult schema deliberately has no verdict field. Worker claims and exit-code assertions are retained only as untrusted diagnostics. The evaluator accepts an EvidenceSnapshot shape, not a WorkerResult, and never reads worker claims.

The evaluator is a deterministic policy function over synthetic check records labelled synthetic_trusted_adapter_fixture. These records are test seams standing in for outputs that future trusted adapters must establish. Their JSON shape, digest-looking fields, producer label, and PASS status are not cryptographic authentication, custody proof, Lean kernel evidence, signature verification, ledger proof, or authorization.

## 3. Implemented regression behavior

- Strict JSON Schema validation; unknown fields and malformed digests fail validation.
- Exact role/digest input binding; missing, extra, changed, or duplicate input entries reject.
- Duplicate check IDs reject.
- A mandatory failed check yields REJECT.
- Missing, unavailable, or not-run mandatory check yields INCONCLUSIVE.
- All required synthetic checks passing yields an ACCEPT machine-verdict fixture.
- HOTL is evaluated separately; progress requires machine ACCEPT plus exact scope/evidence binding and an unexpired sequence bound.

ACCEPT here means only that the synthetic policy fixture is internally complete. It is not an EIS engineering acceptance, security acceptance, proof acceptance, or authorization to progress.

## 4. PR #151 traceability

| PR #151 requirement | Regression coverage | Limitation |
|---|---|---|
| §2.1–2.2 raw worker claims excluded from verdict | Worker schema excludes verdict; evaluator has no worker-claim input | No production ingress/archive |
| §3.1–3.3 kernel wrapper and replay | Required proof_replay check record | No Lean process, kernel, or replay checker |
| §3.4 trusted axiom audit | Future proof/replay adapter boundary only | No axiom inventory or allowlist |
| §3.5 signature-module trust root | Not claimed | No witness validation, mutation testing, or two-person approval |
| §4.1–4.2 canonical report and signed provenance | Required report_integrity check record | No JCS, digest recomputation, signature, or key verification |
| §4.3 nonce lifecycle | Nonce carried in snapshot identity | No nonce issuance, ledger state machine, replay store, or expiry |
| §5 key revocation and anchored ledger | Ledger sequence carried as pinned input | No ledger, key registry, revocation, or external anchor |
| §6 exact input binding | Exact role/digest equality and duplicate rejection | Expected bindings are test inputs; bytes are not retrieved or re-hashed |
| §7.1–7.3 verdict and failure classes | Three verdict values for limited fixture states | Only a subset of failure taxonomy |
| §7.4 separate HOTL gate | Scope/evidence/expiry predicate separate from machine verdict | No identity, signature, key custody, revocation, or approver authorization |
| §8 regression/adversarial testing | Synthetic unit tests | No production security or system qualification |

## 5. Explicitly out of scope

- Cryptographic signature verification, JCS canonicalization, signer registry, key revocation.
- Artifact retrieval, byte hashing, immutable storage, custody receipts.
- Lean compilation, wrapper generation, kernel checking, axiom audit, proof replay.
- Trusted ledger, append-only event sequencing, checkpoint signing, external anchoring.
- Nonce issuance/consumption and task/attempt authorization.
- HOTL identity and authorization verification.
- Conductor integration, service deployment, worker orchestration, or production verdict.
- Paid compute, simulation, external data access, fabrication, or measurement.

## 6. Prototype acceptance criteria

1. Tests are deterministic and synthetic.
2. Worker submission schema cannot carry an authoritative verdict.
3. Worker claims cannot change evaluator output.
4. Input binding violations and duplicates reject.
5. Missing evidence is inconclusive; failed mandatory evidence rejects.
6. HOTL is separate and cannot turn a non-ACCEPT verdict into progress.
7. No production trust, proof, custody, or security verification is claimed.

A passing workflow establishes only that these prototype regressions pass. It does not qualify PR #151 or connect the evaluator to a Conductor acceptance gate.
