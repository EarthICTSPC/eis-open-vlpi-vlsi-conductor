# EIS-CONDUCTOR-TENANT-FAIRNESS-RESULT-001

**Status:** bounded model-checking evidence; experimental  
**Model:** `EISConductorTenantFairness.tla`  
**Configuration:** `EISConductorTenantFairness.cfg`  
**Workflow:** [GitHub Actions run #18 — success](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47673221996)  
**Checked commit:** `4a454d3070c4f084f6ce409eef3c64dee4233d02`

## Model scope

The finite instance contains two tenants (A and B), two jobs per tenant, a global active limit of two, a global queue limit of four, a per-tenant active limit of one, and a per-tenant queue limit of two.

The abstract scheduler uses a round-robin turn:
- A dispatch is enabled only on A's turn and within A's quota and global capacity.
- B dispatch is enabled only on B's turn and within B's quota and global capacity.
- If the current tenant cannot dispatch because its queue is empty, its active quota is full, or global capacity is full, the scheduler can advance the turn.
- Completion releases the active slot.
- Weak fairness assumptions are applied to dispatch, turn advancement, and completion actions.

## TLC result

TLC reported: **“Model checking completed. No error has been found.”**

- States generated: 1,321
- Distinct states found: 450
- States remaining on queue: 0
- Complete state graph depth: 14
- Temporal-property branches checked: 4
- Invariants checked: TypeOK, QueueStatusConsistency, ActiveStatusConsistency, GlobalActiveBound, GlobalQueueBound, TenantActiveQuota, TenantQueueQuota.
- Liveness properties checked: every queued job for tenant A and every queued job for tenant B is eventually dispatched under the model's weak-fairness assumptions.

The CI job also reran the recovery/authorization model and the synthetic async benchmark; all workflow steps passed.

## Interpretation and limitations

This is finite-state evidence for the exact model, configuration, and checked commit. It demonstrates that the modeled two-tenant round-robin policy respects the configured global/per-tenant queue and active limits, and that queued jobs progress under the stated fairness assumptions.

It does **not** establish a production multi-tenant scheduler, weighted fair queuing, priority/deadline behavior, starvation bounds in wall-clock time, tenant data isolation, distributed coordination, or cloud capacity.

The strict one-active-job-per-tenant cap can leave global capacity unused when only one tenant has work. That is an intentional conservative fairness fixture, not a production recommendation. The next scheduler model should evaluate a work-conserving weighted policy (for example, deficit round robin or weighted fair queuing), including controlled borrowing of idle capacity, priority classes, aging, and bounded waiting.

## Evidence discipline

- No GUI, foundry data, PDK, paid simulation, or remote service was used.
- No production quota, weight, SLO, or cloud resource number is inferred from this finite model.
- The system specification remains DRAFT and is not frozen.
