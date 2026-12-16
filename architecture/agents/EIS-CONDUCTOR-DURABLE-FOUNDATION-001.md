# EIS-CONDUCTOR-DURABLE-FOUNDATION-001

**Status:** EXPERIMENTAL FOUNDATION — single-host acceptance passed; not production deployment  
**Version:** 0.1.0  
**Implementation:** Python standard library + SQLite WAL  
**Branch:** research/eis-dataflow-semantics-lowering-001

## 1. Purpose

Establish a durable, transactional baseline for Conductor task state before selecting an agent framework or connecting model workers. This is a deliberately small single-host foundation, not a distributed orchestration service.

## 2. Implemented artifacts

- \`scripts/agents/conductor_durable.py\`: SQLite-backed task, attempt, result, decision, side-effect idempotency, and event operations.
- \`scripts/agents/test_conductor_durable.py\`: restart, concurrency, duplicate-delivery, authority, and event immutability tests.
- \`.github/workflows/eis-conductor-durable-acceptance-001.yml\`: deterministic CI using Python 3.12 and standard-library unittest.

## 3. State model

SQLite tables:
- \`tasks\`: stable task ID, concurrency limit, canonical task state.
- \`attempts\`: per-attempt worker identity, lease state and timestamp.
- \`results\`: immutable canonical result JSON and SHA-256 digest, unique by task/attempt.
- \`decisions\`: one evaluator decision per task; worker status cannot create this row.
- \`side_effects\`: idempotency key, request digest, CLAIMED/COMPLETED state.
- \`events\`: append-only lifecycle event records.

Transactions use \`BEGIN IMMEDIATE\` to serialize competing writers. WAL mode and a busy timeout support concurrent processes sharing one local database file. Foreign-key enforcement is enabled. Database triggers reject event updates and deletes.

## 4. Acceptance evidence

GitHub Actions run [#1 — EIS Conductor Durable Acceptance 001](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49683467615) passed on commit \`474d8841522e84f80b37f1b472d3185cb0190273\`.

Eight tests passed:
1. task, attempt, result and evaluator decision survive closing and reopening the database;
2. worker-reported SUCCEEDED does not self-accept;
3. identical duplicate result is a no-op and conflicting duplicate is rejected;
4. concurrency limit is enforced transactionally;
5. two OS processes racing for one side-effect key produce exactly one successful claim;
6. idempotency key reuse for a different request is rejected;
7. side-effect completion is explicit;
8. lifecycle events cannot be updated.

Classification: \`MEASURED\` for CI process/test outcomes only. This is not production qualification.

## 5. Critical exactly-once boundary

The side-effect ledger atomically grants one claim per idempotency key. It does NOT make an arbitrary external action exactly-once.

A crash can occur after an external service performs an action but before the Conductor records completion. Therefore every external side-effect adapter MUST use one of:
- downstream idempotency support using the same stable key;
- a transactional outbox plus receiver-side deduplication;
- an explicit reconciliation/read-after-crash protocol that can determine whether the action occurred.

A stale \`CLAIMED\` record MUST NOT be blindly re-executed. It requires reconciliation or a declared safe retry rule. The current module intentionally exposes claim and completion separately and does not implement external execution.

## 6. Scope and non-claims

This implementation currently provides:
- durable local task/attempt/result/decision records;
- transactional single-host concurrency enforcement;
- same-host multi-process writer coordination;
- append-only event rows;
- duplicate result detection;
- explicit evaluator authority.

It does NOT yet provide:
- multi-host distributed consensus or replicated storage;
- task dependency scheduling or worker dispatch;
- lease expiry, heartbeat renewal, cancellation or timeout recovery;
- resource-budget metering/enforcement beyond per-task concurrency;
- authenticated principals or authorization verification;
- schema validation at the database boundary;
- event replay/projection rebuild or migration/version management;
- external side-effect execution or guaranteed exactly-once effects;
- backup/restore, encryption-at-rest, retention, monitoring or production operations.

SQLite is appropriate for this first durable acceptance slice on one host. Before multi-host deployment, evaluate a transactional server database and explicit failure model; do not stretch SQLite WAL into a distributed database.

## 7. Next gates

1. Add schema-versioned migrations and database integrity/recovery tests.
2. Add lease expiry, heartbeat, cancellation request/acknowledgement and crash recovery semantics.
3. Add durable event replay and task-state projection consistency checks.
4. Add downstream idempotency/outbox adapter contract and failure-injection tests.
5. Add authorization and budget enforcement at command boundaries.
6. Only then integrate MCP worker adapters. MCP transport remains separate from Conductor authority.
