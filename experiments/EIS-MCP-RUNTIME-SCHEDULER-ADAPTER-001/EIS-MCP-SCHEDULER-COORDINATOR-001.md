# EIS-MCP-SCHEDULER-COORDINATOR-001

**Status:** experimental implementation against frozen contract v1.0.0  
**Branch:** `eis-mcp-scheduler-coordinator-001`

## Scope

This branch resolves the first four scheduler-adapter review findings, freezes the integration contract, and implements a single-process coordinator with integration tests. It is deliberately separate from the baseline MCP interface branch and baseline scheduler-adapter branch.

## Frozen contract

`experiments/EIS-MCP-RUNTIME-SCHEDULER-ADAPTER-001/EIS-MCP-RUNTIME-SCHEDULER-INTEGRATION-001.json`

- Contract ID: `EIS-MCP-RUNTIME-SCHEDULER-INTEGRATION-001`
- Version: `1.0.0`
- Status: `FROZEN`

## R1-R4 resolution

- **R1 — state semantics:** scheduler reservations are `SCHEDULER_RESERVED`. No worker is connected; every coordinator response states `execution_performed=false`.
- **R2 — identity and policy:** coordinator accepts a `TrustedPrincipal` object, not a caller-supplied tenant string. The object must be issued by a trusted resolver in a future transport integration. The current dataclass is a boundary/test fixture, not cryptographic authentication. A policy resolver derives CPU units, paid classification and authorization context from the validated manifest/workload/tenant.
- **R3 — one admission ledger:** coordinator serializes idempotency, canonical ID creation, scheduler admission and coordinator record commit under one process-local re-entrant lock. Scheduler admission precedes coordinator record commit. A failed/partial coordinator commit clears coordinator entries and compensates by cancelling the scheduler job; compensation failure raises `RECONCILIATION_REQUIRED`.
- **R4 — paid work:** the policy decision and approval binding are passed to the scheduler before admission. Invalid paid requests are rejected with no scheduler or coordinator job record. The scheduler independently checks the binding.

## Integration operations

`harness/conductor_coordinator.py` provides:
- `submit_workload(..., principal=TrustedPrincipal(...))`
- `dispatch_next()` — internal reservation only, no worker execution
- `inspect_job(job_id)`
- `cancel_job(job_id, reason)`
- `retrieve_evidence(job_id)`

The coordinator does not change `harness/conductor_interface.py` or `harness/conductor_mcp_server.py` on the independent MCP interface branch. The existing MCP server has no production authentication/principal resolver, so this branch does not wire an unsafe synthetic tenant into its network-facing MCP tools. Transport wiring must wait for a real, reviewed principal resolver.

## Integration tests

Run:
```sh
python -m unittest discover -s tests -p "test_runtime_scheduler.py" -v
python -m unittest discover -s tests -p "test_conductor_coordinator.py" -v
```

Tests cover canonical job identity, same-key replay, fingerprint conflict (manifest/workload/tenant/resource profile/paid approval binding), capacity rejection without coordinator records, fail-closed identity, no request-body tenant override, paid authorization, reservation/execution separation, queued/reserved cancellation, explicit retry-wait cancellation boundary, admission-only evidence, concurrent admission, restart loss, and compensating rollback after partial coordinator commit.

## Limits

- In-memory and single-process only; restart loses state.
- No production authentication, tenant isolation, cryptographic approval, durable storage or distributed transaction.
- No worker claim, task execution, remote dispatch, MCP transport integration, FlexCompute/Tidy3D calls or paid simulation.
- No proof of refinement/equivalence to TLA+.
- Weighted selection is not a time-bounded fairness guarantee.

A green CI run is implementation test evidence for this revision and these cases only.
