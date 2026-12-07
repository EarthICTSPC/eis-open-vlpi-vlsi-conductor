# EIS-MCP-RUNTIME-SCHEDULER-ADAPTER-001 — Independent Review

**Review status:** reviewed; changes requested before MCP integration  
**Reviewed revision:** `9a7224af5a38345a032cd5338e27722da23db654`  
**Test evidence:** GitHub Actions run [47863432089](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47863432089), 12 tests passed  
**Scope:** source review against the three referenced TLA+ modules and the separately versioned MCP interface contract

## Review conclusion

The adapter is a useful first executable, process-local scheduler state machine. It demonstrates bounded admission, weighted ticket selection, retry transitions, cancellation, completion deduplication, resource accounting, and serialized concurrent calls.

It is **not ready for direct MCP integration**. The findings below should be resolved or explicitly accepted in the integration implementation. The green unit suite is evidence for the tested cases only; it is not a refinement proof, liveness proof, security review, or production-readiness assessment.

## Findings

### R1 — High: `RUNNING` currently means scheduler reservation, not workload execution

`dispatch_next` moves a job to `RUNNING` and places it in the active set, while `execution_performed` remains false. There is no worker claim or execution process.

This is internally understandable as an abstraction of the TLA+ active set, but it is ambiguous at the MCP boundary. Do not expose this state as actual workload execution. Before integration, introduce an explicit reservation state/API (recommended public state: `SCHEDULER_RESERVED`) or document and enforce a separate scheduler-state versus execution-state model. A later worker-claim contract may introduce `RUNNING`.

### R2 — High: tenant identity and policy context are absent from the current MCP submission contract

The current MCP `submit_workload` accepts only manifest digest, workload class, and idempotency key. It has no trusted tenant identity, CPU/resource request, or paid-work authorization context.

The scheduler requires a tenant and optionally uses CPU units, paid status, and authorization fields. Do not accept an untrusted client-supplied tenant as an identity assertion. Integration must obtain tenant/operator identity from an authenticated principal or an explicitly trusted local test fixture. Resource requests must be derived from validated manifest/policy data, not blindly trusted from an MCP caller.

### R3 — High: two admission ledgers would create split-brain job state

The MCP interface currently owns its own job map, idempotency map, and queue-capacity count. The scheduler independently owns its job map and queues. Naively calling both creates partial-write risks (MCP job created but scheduler rejects, or scheduler accepts while MCP bookkeeping fails).

The integration contract must establish one coordinator/transaction boundary. Within the current in-memory prototype, use one service-level lock and order operations so that scheduler admission succeeds before the MCP job/idempotency record is committed. Idempotent replay must return the existing scheduler job and must never submit a second scheduler record. If a later operation fails, define compensating rollback or fail closed without leaving an orphan.

### R4 — Medium: paid-gate failure can block a tenant queue head indefinitely

A paid job without matching approval remains `QUEUED`; dispatch skips that tenant's head entry and does not inspect later entries in that tenant queue. The current adapter has no operation to amend approval after admission.

The integrated path should validate the approval/budget/operation/digest binding before scheduler admission. Invalid paid work should be rejected or placed in an explicitly non-dispatchable hold state outside the runnable queue. Never silently bypass or execute it.

### R5 — Medium: retry-wait cancellation is not supported

`cancel` accepts `QUEUED` and active `RUNNING` states, but rejects `RETRY_WAIT`. The recovery TLA+ module has cancellation actions for queued and active jobs but no retry-wait cancellation action either. The MCP interface currently supports cancellation only while queued.

The integration contract must state the initial supported cancellation window. Recommended v0: queued and scheduler-reserved states only; retry-wait cancellation is a follow-on transition that must be specified and tested before being advertised.

### R6 — Medium: weighted dispatch is not a wall-clock fairness guarantee

The adapter implements weighted ticket/credit selection when `dispatch_next` is called. It does not independently schedule calls, guarantee worker availability, or establish a time-bounded service share. The TLA+ weighted model's progress properties depend on its weak-fairness assumptions.

Describe the guarantee narrowly as weighted selection among eligible queued tenants under repeated dispatch opportunities and available capacity. Do not claim latency fairness or starvation bounds.

### R7 — Medium: the runtime is a behavioral implementation, not a proven refinement

The recovery model includes status, queue/active membership, attempt count, committed set, delivery count, and CPU reservations. The weighted model includes tenant turn and credits. The runtime maps many of these concepts, but also adds per-tenant queue limits and variable CPU units; the weighted model itself does not model CPU accounting. The separate tenant-fairness model has a per-tenant active quota that this implementation intentionally does not enforce.

Maintain an explicit mapping table and add model-derived invariant checks across all transitions. Any deliberate divergence must be documented rather than presented as equivalence.

### R8 — Low: process-local locking and state limits concurrency and recovery claims

The `RLock` serializes calls within one Python process. It does not coordinate multiple processes or replicas. Restart loses jobs, idempotency records, reservations, and completion records. The current restart test correctly documents this limitation.

Do not run multiple MCP server replicas against independent in-memory instances and claim shared scheduling. Durable state and distributed coordination require separate contracts.

## Positive findings

- Admission validates job ID, tenant, CPU units, queue bounds, and duplicate scheduler job IDs.
- Mutating and read operations are guarded by a re-entrant process-local lock.
- Worker loss releases reserved CPU and follows the configured attempt threshold.
- Completion releases active capacity and rejects a conflicting duplicate result digest.
- Cancellation releases queue or active reservation membership.
- The paid gate fails closed for absent or mismatched local approval fields.
- The 12-test CI run includes concurrent admission, capacity, retry, cancellation, completion replay, paid gate, and restart semantics.

## Required gates before MCP integration

1. Resolve R1: distinguish scheduler reservation from actual execution in the state vocabulary and API.
2. Resolve R2: define trusted tenant identity and resource/authorization context sources.
3. Resolve R3: define a single coordinator and atomic idempotent admission sequence.
4. Resolve R4: define paid-work pre-admission validation and non-dispatchable failure behavior.
5. Resolve R5: freeze the v0 cancellation window.
6. Add integration tests for MCP submit/replay/cancel/inspect/evidence against the scheduler-backed service.
7. Add transition-level invariant tests and retain explicit process-local/non-durable limits.

## Non-claims

This review does not establish formal refinement to TLA+, distributed scheduling, worker execution, production security, durable recovery, FlexCompute integration, simulation throughput, layout generation, or physical/foundry qualification.


## Resolution record — integration branch

The following changes are made on the dedicated `eis-mcp-scheduler-coordinator-001` branch; the baseline adapter branch remains unchanged.

- **R1 resolved in code:** active scheduler reservations now use `SCHEDULER_RESERVED`, never `RUNNING`. The result continues to report `execution_performed=false`.
- **R2 resolved in frozen contract:** tenant identity must come from an injected trusted principal resolver; request-body tenant fields are not identity. Resource requirements are derived from validated manifest/policy profiles.
- **R3 resolved in frozen contract:** one coordinator lock owns the idempotency/job ledger and scheduler admission sequence. Canonical scheduler admission occurs before coordinator record commit; compensating cancellation is required if commit fails.
- **R4 resolved in code and contract:** paid authorization is validated before scheduler admission. Invalid paid submissions raise `PermissionError` and create no scheduler job; scheduler retains an independent fail-closed predicate.

The frozen machine-readable integration contract is `EIS-MCP-RUNTIME-SCHEDULER-INTEGRATION-001.json`, version 1.0.0. Contract freeze is a design baseline, not evidence that the coordinator has been implemented or tested.

R5 (retry-wait cancellation), R6 (time-bounded fairness), R7 (formal refinement), and R8 (durability/distributed coordination) remain explicitly bounded limitations or future work.
