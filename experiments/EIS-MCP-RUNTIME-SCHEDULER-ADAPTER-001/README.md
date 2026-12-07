# EIS-MCP-RUNTIME-SCHEDULER-ADAPTER-001

**Status:** experimental runtime reference; not production scheduler  
**Version:** 0.1.0  
**Branch:** `eis-mcp-runtime-scheduler-adapter-001`

## Purpose

Implement a separate, deterministic, testable runtime scheduler component using the existing TLA+ models as behavioral references. This branch is based on `eis-conductor-federated-scheduler-001`; it does not modify that model branch or the separately tested MCP interface branch.

The adapter is an executable Python state machine. It is not generated from TLA+, mechanically refined from TLA+, or formally proven equivalent to TLA+.

## Behavioral references

- `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/EISConductorRecovery.tla`
- `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/EISConductorTenantFairness.tla`
- `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/EISConductorWeightedScheduler.tla`

Model evidence/configurations:

- `MODEL-CHECK-RESULT-001.md` / `EISConductorRecovery.cfg`
- `TENANT-FAIRNESS-RESULT-001.md` / `EISConductorTenantFairness.cfg`
- `WEIGHTED-SCHEDULER-RESULT-001.md` / `EISConductorWeightedScheduler.cfg`

Finite model fixtures use two tenants, global active capacity 2, global queue capacity 4, per-tenant queue capacity 2, and weighted tickets A=2 / B=1. Recovery uses MaxAttempts=2 and CPU capacity 2 with one CPU unit per job.

## Runtime adapter mapping

| TLA+ behavior | Runtime operation | Executable check |
|---|---|---|
| bounded Submit | `submit` | global and per-tenant queue bounds |
| Dispatch / active bound | `dispatch_next` | global active and CPU capacity |
| tenant turn | weighted ticket state | A/B/A dispatch cycle |
| weighted credit / Refill | `credits`, `turn`, refill | 2:1 ticket cycle |
| WorkerLost | `worker_lost` | attempt increment and retry/fail transition |
| RequeueRetry | `requeue_retry` | bounded retry admission |
| Complete / committed | `complete` | single logical commit; duplicate delivery idempotency |
| CancelQueued / CancelRunning | `cancel` | queue/active removal and resource release |
| PaidGate | dispatch-time authorization check | fail closed on missing/mismatched approval, budget, operation or digest |
| reservedCpu accounting | resource reservation | reserved CPU equals active reservations |

The fairness model's rigid one-active-job-per-tenant limit is not imposed. The weighted model is selected because it has no per-tenant active cap and can use otherwise-idle global capacity.

## Explicit scope and limits

- In-memory process-local state only; restart loses all jobs and scheduler state.
- Single-process only; no distributed lock, consensus, multi-region coordination or durable ledger.
- No worker process, task execution, remote dispatch, network transport or MCP server integration in this milestone.
- No wall-clock starvation bound or service-share guarantee.
- No priority, deadline, aging, variable-duration fairness, or tenant isolation.
- No production cryptography, credentials, identity provider, KMS/HSM or production authorization service.
- The paid gate is a local testable predicate, not an authority or security boundary.
- No FlexCompute/Tidy3D calls, paid simulation, layout export, fabrication or physical qualification.

## Verification

Run locally: `python -m unittest tests.test_runtime_scheduler -v`

GitHub Actions runs adapter unit tests and checks that the referenced TLA+ source files are present. A green run is implementation test evidence for this exact code revision. It does not prove equivalence to the TLA+ models or establish production readiness.

## Next gate

After independent review and green tests, define a narrow adapter protocol for the existing MCP interface: map accepted MCP job IDs, tenant/policy context, and idempotency keys to scheduler records. Keep durable persistence, worker execution, remote dispatch, and federation as separate subsequent contracts and authorization gates.
