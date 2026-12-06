# EIS-CONDUCTOR-WEIGHTED-SCHEDULER-RESULT-001

**Status:** bounded model-checking evidence; experimental  
**Model:** `EISConductorWeightedScheduler.tla`  
**Configuration:** `EISConductorWeightedScheduler.cfg`  
**Workflow:** [GitHub Actions run #23 — success](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47675033630)  
**Checked commit:** `58f521d3d7d76e56b311c3b4bb0155dd763885a9`

## Model scope

The finite instance contains two tenants (A and B), two jobs per tenant, global active capacity two, global queue capacity four, and a per-tenant queue bound of two. The experimental static dispatch weights are A=2 and B=1.

The model uses a weighted round-robin ticket cycle:
- A may dispatch up to two jobs per ticket cycle.
- B may dispatch up to one job per ticket cycle.
- A tenant with no queued work is skipped.
- Tickets refill when queued work remains, global active capacity is available, and neither tenant can currently dispatch.
- There is no per-tenant active cap; a tenant may use otherwise-idle global capacity. Global active and queue bounds remain enforced.

## TLC result

TLC reported: **“Model checking completed. No error has been found.”**

- States generated: 2,263
- Distinct states found: 800
- States remaining: 0
- Complete state graph depth: 16
- Temporal-property branches checked: 4
- Checked invariants: TypeOK, QueueStatusConsistency, ActiveStatusConsistency, GlobalActiveBound, GlobalQueueBound, TenantQueueBound, NoDuplicateMembership, CreditBound.
- Checked temporal properties: every queued job for tenant A and every queued job for tenant B eventually reaches RUNNING or DONE under the model's weak-fairness assumptions.

The same workflow also passed the existing recovery/authorization model, existing tenant round-robin model, and synthetic async benchmark.

## Interpretation and limitations

This is finite-state evidence for the exact model, configuration, and checked commit. It supports the feasibility of a weighted-ticket policy with bounded global admission and no rigid per-tenant active cap. The model allows a tenant with work to consume available global slots when the other tenant has no queued work.

It does **not** establish:
- a production scheduler or distributed multi-region coordination;
- weighted fair queuing or deficit round robin;
- priority classes, aging, deadlines, or wall-clock waiting bounds;
- a strict service-share guarantee under variable job durations;
- tenant data isolation, durable ledger correctness, or cloud capacity;
- a cross-jurisdiction federation or compliance determination.

The 2:1 weights are a test fixture, not a recommended production policy. Production weights, borrowing limits, priority, aging, and service objectives require workload evidence and operator policy.

## Evidence discipline

No remote peer, paid cloud resource, PDK, foundry data, paid simulation, or GUI was used. The federation architecture note is a separate DRAFT and is not implemented by this scheduler model. The system specification and federation note remain DRAFT; neither is frozen.
