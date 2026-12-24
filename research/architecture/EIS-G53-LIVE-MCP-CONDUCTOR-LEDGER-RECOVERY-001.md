# EIS-G53-LIVE-MCP-CONDUCTOR-LEDGER-RECOVERY-001

**Gate:** G5.3 — live MCP-to-Conductor durable ledger recovery  
**Status:** Implementation / CI evidence pending  
**Base:** G5.2 PR #166  
**Scope:** Pinned MCP Inspector modern-Tasks fixture, live Streamable HTTP fault proxy, real append-only SQLite WoodLedger, G5.1 recovery primitives.

## Objective

Close the G5.2 gap: the Conductor ledger, not a client-owned JSON journal, must own remote task create intent, ambiguity and remote-ID observation across process restarts.

## Required sequence

1. Client invokes the WoodLedger bridge to append `REMOTE_TASK_CREATE_INTENT` before remote `tools/call`.
2. If create response contains a valid remote task ID, client appends `REMOTE_TASK_ID_OBSERVED` before polling.
3. If create response is lost after upstream execution, client appends `REMOTE_TASK_CREATE_AMBIGUOUS`. Restart calls `reconcile_remote_task`; without a durable remote ID it must return `INCONCLUSIVE` and automatic retry false.
4. If a polling response is lost, the already-recorded remote ID is recovered from the WoodLedger. Restart resumes `tasks/get` using that exact ID; it does not issue another `tools/call`.
5. After each restart, inspect the persisted SQLite ledger and verify its complete hash chain.

## Acceptance criteria

- Actual Streamable HTTP MCP traffic passes through the G5.2 response-dropping proxy.
- The live client writes to the actual G5.1 `WoodLedger` through a narrow Python bridge invoking `recovery.py`.
- Lost-create case produces exactly one create call, one durable create intent and one durable ambiguity event; restart returns INCONCLUSIVE with no retry.
- Lost-poll case has exactly one create intent and one observed remote ID; restart obtains that ID from the ledger and resumes polling the same remote task.
- SQLite DB is reopened by separate client processes; hash-chain verification succeeds after each process boundary.
- G4 regression remains green; evidence, DB files, proxy logs, environment and source hashes are preserved.
- EIS acceptance remains NOT_ISSUED.

## Explicit nonclaims

The Inspector fixture is synthetic, not a production provider. Lost create remains INCONCLUSIVE because no universal provider-side lookup by idempotency key is assumed. This is a single-host CI scenario using sequential client processes and local SQLite, not distributed concurrency, multi-host lease/fencing, exactly-once remote execution, production provider behavior, external artifact URI retrieval, signed receipts, external anchoring, EIS acceptance, HOTL approval or production readiness.
