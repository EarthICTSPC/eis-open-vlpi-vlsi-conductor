# EIS-G5.1-ADVERSARIAL-RECOVERY-CUSTODY-001

**Gate:** G5.1 — adversarial recovery and artifact custody  
**Status:** PASS — synthetic fault-injection model only; see inspected CI evidence  
**Base:** `research/eis-mcp-to-conductor-g5-e2e-001`  
**Scope:** Deterministic fault-injection model, durable synthetic service registry, Conductor SQLite ledger, and existing G4 artifact verifier.

## Purpose

G5 established a successful synthetic MCP Tasks exchange and local Conductor binding. G5.1 attacks the ambiguous boundaries that G5 did not exercise. It must not imply that MCP Tasks itself provides idempotency, exactly-once delivery, durable service state, or crash recovery.

## Failure scenarios and required disposition

| Scenario | Injection | Required behavior |
|---|---|---|
| Duplicate remote create delivery | Deliver the same logical create twice to a synthetic service with an explicit idempotency-key contract | One remote task identity; duplicate request returns the original ID |
| Lost create response | Service commits task, caller loses response | Conductor records ambiguity; retry is prohibited unless service idempotency is explicitly established; same key may safely reconcile in the synthetic idempotent service |
| Crash after remote create, before ledger binding | Service task exists; process stops before Conductor records remote ID | Recover only from a durable, identity-bound journal; otherwise INCONCLUSIVE and no blind recreate |
| Remote task service restart | Close/reopen synthetic service process/database, then query same remote ID | Task ID, terminal state and result remain available in the synthetic durable-service model |
| Artifact corruption | Alter bytes after remote result receipt but before G4 custody validation | G4 recomputes digest/size and REJECTS; EIS acceptance remains NOT_ISSUED |

## Conductor recovery contract

- Append `REMOTE_TASK_CREATE_INTENT` before attempting remote task creation. The intent binds EIS task, attempt and idempotency key.
- Record `REMOTE_TASK_ID_OBSERVED` only after the ID is received or recovered from a durable journal.
- Record `REMOTE_TASK_CREATE_AMBIGUOUS` when the response outcome cannot be established.
- Ambiguous create without a durable remote ID returns `INCONCLUSIVE`; automatic retry is explicitly false.
- A disk-persisted journal must match EIS task ID, attempt ID, the original idempotency key and remote task ID. Any mismatch against the ledger is REJECTED.
- The recovery functions never dispatch a remote create request. Dispatch and reconciliation remain separate actions.
- The remote synthetic registry deduplicates only because its own test contract implements a unique idempotency key. MCP core does not confer that property.

## Test architecture

`conductor_wood/recovery.py` supplies append-only Conductor intent/observation/ambiguity/reconciliation primitives. `conductor_wood/test_g51_recovery.py` uses a SQLite-backed synthetic remote service and the real G4 `bind_specialist_result` adapter. The service database survives service-object recreation; the crash-window test writes the remote identity journal to disk, discards in-memory state, reloads it and reconciles against a newly opened Conductor ledger. The artifact-corruption case reuses the G5 sidecar/manifest construction and passes tampered bytes to G4.

## Evidence

The final tested commit `85e4ed711141da6b6aca12ab8411c032d60bea03` passed the G5.1 push and PR workflows. The G4 regression suite passed 44 tests; G5.1 passed 11 adversarial tests. The uploaded artifact (ID `17775583494`) has SHA-256 `d26ec0ab6538819d893679164669af9dacf75396172d5e32eefd10bab1221ac6`; it was downloaded and inspected. See `evidence/mcp-conductor-g51/G5.1-ADVERSARIAL-RECOVERY-CUSTODY-001.md`.

## Acceptance criteria

1. Duplicate delivery with the same supported service idempotency key produces one remote task.
2. Lost create response is INCONCLUSIVE before reconciliation; no automatic retry is permitted.
3. Repeating the same key against the explicitly idempotent synthetic service returns the original remote ID and does not create a second task.
4. Crash after remote creation recovers from a matching durable journal.
5. Crash without a durable remote ID remains INCONCLUSIVE; no new task is created.
6. Synthetic service restart preserves remote task state and result.
7. Conflicting journal/ledger identities are REJECTED.
8. Corrupted artifact bytes are REJECTED by G4 digest/size verification.
9. Every path preserves Conductor authority; EIS acceptance is NOT_ISSUED.

## Explicit limitations

This gate is a **fault-injection model**, not a live MCP transport test. The durable synthetic service is not MCP Inspector or a production provider. It demonstrates the EIS-side state machine and a service-side idempotency contract in a controlled test double. It does not prove that any real provider supports idempotency keys, task lookup by correlation key, durable remote state, or restart recovery.

Not tested: distributed multi-process leases/fencing, real provider duplicate delivery semantics, network partition behavior, service-side exactly-once execution, external artifact URI streaming, signed receipts, external anchoring, HOTL approval, EIS acceptance, or production readiness. Where provider reconciliation cannot establish identity, the required result is INCONCLUSIVE and human/operator reconciliation—not blind retry.
