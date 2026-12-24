# EIS G4 — Specialist Result / Conductor Ledger Integration

**Artifact:** EIS-G4-SPECIALIST-CONDUCTOR-INTEGRATION-001  
**Status:** Synthetic integration reference implemented; CI PASS  
**Branch:** `research/eis-g4-specialist-conductor-integration-001`  
**Base:** `research/eis-conductor-contract-reconciliation-001`  
**Scope:** Public synthetic tasks only. No provider dispatch, private data, paid simulation, fabrication, or EIS acceptance.

## 1. Purpose

G3 established that the specialist execution sidecar and artifact manifest schemas can accept valid records and reject selected malformed or authority-violating records. G4 connects those records to the existing append-only SQLite `WoodLedger` and deterministic replay model.

The integration must preserve four distinct authorities:

- Specialist service reports remote execution state.
- Producer submits artifacts and provenance.
- Conductor validates identity, contract, idempotency, custody and ledger history.
- EIS machine verdict and human approval remain independent; a producer cannot issue either.

## 2. Intake sequence

1. Require the canonical EIS task snapshot to exist in the ledger.
2. Require the specialist task contract to match the `specialist_task` object frozen in that snapshot.
3. Compute a canonical submission digest and a separate scoped-idempotency digest.
4. Append `SPECIALIST_SUBMISSION_RECEIVED`, retaining remote event IDs/sequences as remote values.
5. Validate the G3 sidecar and manifest schemas.
6. Cross-check EIS task, service task, attempt, worker/version, status mapping, input bindings, producer identity and manifest reference.
7. Recompute SHA-256 and byte size for each supplied artifact byte string.
8. Append `SPECIALIST_CONTRACT_VALIDATION` and `SPECIALIST_ARTIFACT_CUSTODY` records.
9. Permit deterministic Conductor replay to reconstruct its machine verdicts from the original canonical task snapshot, independently of the specialist's claims.

## 3. Outcomes

| Result | Meaning |
|---|---|
| `VALIDATED_FOR_EXAMINATION` | Schema, cross-record identity and supplied artifact bytes validated; ready for independent examination, not accepted by EIS |
| `REJECTED` | Invalid schema, identity, status mapping, idempotency conflict or artifact digest/size mismatch |
| `INCONCLUSIVE` | Required artifact bytes were not available for independent verification |

The adapter returns `eis_acceptance=NOT_ISSUED` for every outcome. No producer field can override the Conductor machine verdict or human authority.

## 4. Idempotency and sequence spaces

The integration deduplicates on the declared idempotency key and scope, in addition to protecting a binding ID against reuse with a different payload. A retry with the same scoped key and same logical payload returns the prior validation. Reuse with a different logical payload is rejected. An inconclusive custody check may be retried when the exact same manifest's bytes become available, without recording a second submission receipt.

Remote event sequence numbers and IDs are stored in explicitly named `remote_event_sequences` and `remote_event_ids` fields. They are never treated as Conductor ledger sequence numbers. The SQLite ledger's own event IDs and hash chain remain a separate local sequence/integrity domain.

## 5. Artifact custody

For each declared artifact, the integration requires bytes keyed by artifact ID and independently recomputes SHA-256 and byte size. Missing bytes yield INCONCLUSIVE; a digest or size mismatch yields REJECTED. This test harness accepts bytes from an in-memory mapping. It does not yet retrieve remote artifacts from a provider URI or establish external custody.

## 6. G4 verification

Final CI run: [51601913734](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51601913734)  
Tested commit: `5e1b3c6e961df8a171e488ff06fafe6040b86d27`  
Job: `159491986222`  
Result: **44 tests passed; 0 failures; 0 errors.**  
Runtime: CPython 3.13.18; `jsonschema==4.25.1`.  
Uploaded report artifact: `17774478575`  
Artifact SHA-256: `d2a5f672443ed0526efc0f659844aa51b5b2a97ba5c976658d7692bc3857de8d`

Coverage includes the existing Wood runtime/orchestration/recovery suites and G4 integration cases for:

- Valid task/service/attempt binding and artifact-byte hash/size verification.
- Producer self-acceptance rejection.
- Attempt and manifest identity mismatch.
- Artifact digest/size mismatch and missing-byte INCONCLUSIVE.
- Binding-ID and scoped-idempotency duplicate handling.
- Conflicting idempotency-key reuse.
- Remote and Conductor sequence-space separation.
- Retry after missing artifact bytes without duplicate receipt.
- No-artifact tasks.
- Canonical task snapshot binding.
- Invalid remote status mapping.
- Malformed untrusted structures fail closed without crashing.
- Specialist validation does not issue or alter Conductor machine verdicts.
- SQLite restart/replay preserves the ledger chain and idempotent result.

## 7. Diagnostic history

- First G4-only run passed 12 integration tests but emitted SQLite ResourceWarnings because the existing ledger connection context did not explicitly close connections.
- The connection context was changed to close SQLite connections deterministically.
- The first complete suite run then exposed a pre-existing brittle assertion in `test_orchestrator.py`: it expected the worker-result event at fixed event index 1, although lifecycle events precede it. The assertion now checks event membership for the task rather than assuming a position.
- The subsequent complete run #11 passed all 44 tests. Earlier failed runs remain preserved and are not counted as passing evidence.

## 8. Explicit limitations / next gate

G4 is a **local synthetic Conductor integration**, not a live MCP-to-Conductor production path.

Not established:

- Wiring the G2 raw MCP Tasks client/transport to this ledger adapter.
- Provider artifact URI retrieval, streaming and durable byte custody.
- Distributed leases, fencing, cancellation, notifications or worker restart recovery.
- Production database durability, multi-process concurrency, external ledger anchoring or signatures.
- Signed MachineVerdictRecord trust/revocation/nonce protocol.
- EIS acceptance, HOTL approval or release.

**G4 disposition:** PASS for local synthetic specialist contract binding, ledger persistence, idempotency, artifact-byte verification and replay independence. G5 should connect the already-tested MCP Tasks client to this adapter using a synthetic local service and injected failure boundaries. Do not promote this result to production readiness.
