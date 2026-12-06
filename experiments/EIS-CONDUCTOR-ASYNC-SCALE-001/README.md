# EIS-CONDUCTOR-ASYNC-SCALE-001

**Status:** experimental plan; awaiting first CI run  
**Branch:** `eis-conductor-async-scale-001`  
**Specification:** `EIS-CONDUCTOR-SYSTEM-SPEC-001 v0.1.0`

## Purpose

Measure how an asynchronous CONDUCTOR prototype behaves as offered concurrency increases. This is a controlled software-scheduler benchmark, not a cloud capacity forecast.

## Test design

- Official MCP Python SDK v2, pinned at `mcp==2.3.0`, in an isolated environment.
- In-memory MCP client/server transport; no remote endpoint or credentials.
- Increasing offered concurrency: 2, 4, 8, 16, 32, 64.
- Server-side bounded active handlers: 8.
- Bounded admission queue: 64 outstanding requests.
- Deterministic synthetic tool service times with a small mix of short, medium, and long jobs.
- Measure throughput, p50/p95/p99 latency, queue wait, handler service time, maximum active handlers, rejection/backpressure, cancellation, retry, idempotency, and process resource peaks where available.
- Include deterministic fault injection for one transient failure and duplicate idempotency submission.
- Cancellation test verifies a cancelled task does not later report successful completion.
- Retry test verifies bounded attempts and that a retry uses the same logical idempotency identity but a distinct attempt identity.

## Scope and safety

- No GUI, browser automation, Tidy3D simulation, FlexCompute service, paid compute, PDK, or foundry data.
- No external network service is called by the experiment itself.
- Synthetic workloads only. Resource metrics are process-local observations, not cloud billing measurements.
- The MCP server concurrency test and scheduler behavior are separate evidence dimensions; this benchmark must not imply cloud-scale production capacity.

## Initial acceptance

1. MCP calls overlap under load.
2. Active handler count never exceeds 8.
3. Admission is bounded and overload is explicitly rejected/deferred.
4. Cancellation is observed and terminal state remains cancelled.
5. A transient retry is bounded and recorded.
6. Duplicate idempotency submissions do not duplicate the committed logical result.
7. Results include per-concurrency throughput/latency/queue metrics and environment versions.
8. CI artifacts preserve JSON/CSV results.

## Follow-on tests

- Multi-tenant fair-share and starvation.
- Worker process/container isolation and memory/CPU limits.
- Worker crash, lease expiry, redelivery, and durable ledger recovery.
- Persistent queue and object-store behavior.
- Cloud autoscaling, regional placement, real cost and energy telemetry.
- Larger VLPI-like task graphs and heterogeneous worker pools.

The experiment's limits are deliberately small. Increase them only after reviewing observed memory, latency, and CI runner behavior.
