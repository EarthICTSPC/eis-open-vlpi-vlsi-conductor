# EIS-MCP-RUNTIME-SCHEDULER-INTEGRATION-001

**Status:** FROZEN — v1.0.0 design contract  
**Version:** 0.1.0  
**Branch:** `eis-mcp-runtime-scheduler-adapter-001`

## Purpose

Define how the separately tested EIS MCP interface and the experimental runtime scheduler adapter can be connected without creating two competing job ledgers or implying that scheduler reservation is workload execution.

This document does not implement integration and does not change either existing component.

## Review disposition

The runtime adapter was reviewed at commit `9a7224af5a38345a032cd5338e27722da23db654`. Its 12-test green CI run is recorded at [run 47863432089](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47863432089).

Review findings and required gates are in `EIS-MCP-RUNTIME-SCHEDULER-ADAPTER-REVIEW-001.md`.

**Conclusion:** useful first executable state machine; not ready for direct MCP integration.

Review findings R1-R4 are resolved as contract and adapter prerequisites on this dedicated integration branch:
1. R1: explicit `SCHEDULER_RESERVED` state; no execution claim.
2. R2: trusted principal resolver; tenant is never caller-supplied identity; resource profile derived from validated manifest and policy.
3. R3: one coordinator lock and canonical job ID; scheduler admission precedes coordinator record commit, with compensating cancellation on commit failure.
4. R4: paid approval/budget/operation/digest validated before scheduler admission, with an independent scheduler-side fail-closed check.

Other findings cover paid-work head-of-line blocking, retry-wait cancellation, fairness claim limits, model-to-code divergence, and process-local state.

## Proposed v0 architecture

```text
MCP client
   |
   v
MCP server (transport and schema boundary)
   |
   v
Coordinator service (one process-local transaction boundary)
   |                         |
   |                         +--> idempotency map / canonical MCP job record
   v
Runtime scheduler adapter
   |
   +--> bounded tenant queues
   +--> weighted selection
   +--> active capacity/resource reservations

No worker is connected. No workload executes.
```

The coordinator is the only admission authority. It resolves trusted tenant context, validates policy and paid approvals, derives resource requirements, and serializes idempotency plus scheduler admission. The scheduler owns queue and reservation state. The MCP server delegates; it does not maintain a second independent queue.

## Identity and idempotency

- The coordinator creates the canonical `EIS-JOB-...` identifier and passes the same ID to the scheduler.
- The existing MCP idempotency key remains coordinator-owned and process-local.
- Same key plus identical request fingerprint returns the original job without a second scheduler submission.
- Same key plus a changed manifest, workload class, tenant, resource profile, or approval binding is rejected.
- The current unauthenticated reference MCP server cannot establish a production-trusted tenant. Integration tests may inject a clearly marked synthetic trusted principal; production identity is out of scope.

## State semantics

Resolved R1: the integration-branch adapter uses `SCHEDULER_RESERVED` for active-set membership and reserved scheduler capacity. It does **not** represent worker execution. The independently maintained baseline scheduler branch remains unchanged.

The proposed public MCP state is `SCHEDULER_RESERVED`. The response must continue to state `execution_performed=false`. A public `RUNNING` state is reserved for a future worker-claim/execution contract.

## Paid work and resource profiles

- Tenant identity comes from a trusted principal or explicit test fixture, never a free-form client field.
- CPU/resource units come from a versioned policy/resource profile applied to a validated manifest.
- Paid-work approval, budget authorization, operation, and input digest must be validated before a paid request enters the runnable queue.
- The scheduler's local paid gate remains a defense-in-depth check, not an authorization authority.

## v0 operation boundaries

- MCP `submit_workload`: coordinator validates, checks idempotency, admits once to scheduler, then commits the canonical MCP record.
- MCP `inspect_job`: combines immutable coordinator request data with scheduler-derived status.
- MCP `cancel_job`: delegates to scheduler; v0 supports queued and scheduler-reserved cancellation only.
- MCP `retrieve_evidence`: returns an admission/reservation receipt and explicit limitations, never simulation or physical evidence.
- Scheduler `dispatch_next`: internal coordinator operation, not a public MCP tool; it reserves capacity but does not start execution.

If scheduler admission fails, no MCP job/idempotency record is committed. If a partial commit occurs, the coordinator must compensate by cancelling the scheduler record; failed compensation produces an explicit reconciliation error.

## Required contract tests

The machine-readable contract lists required tests. The most important are:
- no duplicate scheduler admission on MCP idempotent replay;
- no partial MCP record when scheduler admission rejects capacity;
- trusted tenant cannot be overridden by request input;
- paid approval is validated before runnable admission;
- reservation never becomes a false execution claim;
- cancellation releases scheduler capacity exactly once;
- concurrent submissions preserve the single coordinator boundary.

## Explicit limits

This is a design contract only. It does not connect the MCP server and scheduler, enable execution, add durability, establish distributed coordination, or provide production authentication/security. No FlexCompute/Tidy3D calls or paid services are involved.

## Frozen contract and next implementation gate

The machine-readable contract is frozen as v1.0.0. Its JSON is validated in CI. The next implementation work is the coordinator adapter on this dedicated branch, followed by integration tests. The original MCP interface and scheduler branches remain independently testable and unchanged. Retry-wait cancellation and worker execution remain separately specified future changes.
