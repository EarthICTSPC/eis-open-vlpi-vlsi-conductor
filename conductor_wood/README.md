# EIS Conductor Wood — public synthetic reference

Local, single-operator reference loop. Only public synthetic task graphs are accepted.

## Run
From the repository root, validate the JSON Schema fixture as documented in the CI workflow, then run:
python -m unittest discover -v
from conductor_wood.

## Task lifecycle and recovery
Lifecycle events are append-only: TASK_SNAPSHOT_ACCEPTED, TASK_ACCEPTED,
TASK_EVALUATION_STARTED, optional UNTRUSTED_WORKER_RESULT, zero or more
CONDUCTOR_MACHINE_VERDICT events, TASK_RECONCILED and TASK_COMPLETED.
An interrupted task may have only a prefix of these events. Calling intake
again with the same task ID and same canonical snapshot invokes deterministic
reconciliation from the recorded snapshot. Reusing the task ID with a different
snapshot digest fails closed with TASK_ID_REUSE_WITH_DIFFERENT_SNAPSHOT.

Intake performs PUBLIC_ONLY preflight before any worker call or ledger write,
stores a canonical detached snapshot, optionally records an untrusted worker
result, then computes verdicts independently. Replay verifies the ledger chain,
loads the recorded snapshot, validates its digest and PUBLIC_ONLY scope, and
reconstructs verdicts without consulting worker output. Existing verdict events
must exactly match reconstructed records or replay fails closed. Only missing
verdict events are appended.

## Integrity boundary and nonclaims
SQLite commits locally. The hash chain is tamper-evident, not tamper-proof: an
operator with database access can rewrite the database and recompute it. There
is no signature, external anchor, trusted timestamp, distributed consensus or
cryptographic custody claim. Snapshot digest binds the submitted graph, not
independently fetched package bytes or a verified dependency closure. The
evaluator is not a Lean kernel verifier and does not prove physical correctness.
The worker callback is not a sandbox or production scheduler. Failure injection
tests cover selected event boundaries; they do not establish power-loss durability
or distributed recovery.

Not implemented: signed MachineVerdictRecord trust/revocation/nonce protocol,
proof replay, complete dependency impact engine, production lease recovery,
HOTL identity/approval, closed tenancy, private data handling, or physical/paid
execution.

**Theory once. Engineering many times. Evidence every time.**
