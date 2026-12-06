# EIS CONDUCTOR async scale and recovery experiment

**Status:** experimental; specification remains DRAFT and is not frozen.  
**Branch:** `eis-conductor-async-scale-001`

## Purpose

Keep the scheduler benchmark and the finite-state recovery model as separate evidence dimensions. The benchmark measures a synthetic in-memory async tool service. TLC explores a bounded abstract job lifecycle. Neither establishes production cloud capacity, physical design correctness, or VLPI performance.

## Formal model

- `EISConductor.tla` is the original lifecycle sketch.
- `EISConductorRecovery.tla` is the expanded bounded model checked by CI.
- The recovery model includes bounded queue/concurrency/CPU reservations, worker loss, bounded retries, retry requeue, completion, duplicate completion delivery, queued/running cancellation, and paid-job dispatch authorization.
- Paid dispatch requires approval and budget authorization bound to the same operation and input digest.
- TLC checks the configured finite instance in `EISConductorRecovery.cfg`.

The model is an abstraction, not a production implementation proof. In particular, the current finite model does not establish distributed consensus, durable storage behavior, tenant isolation, real cloud autoscaling, fairness, or linearizability.

## Async benchmark

The benchmark uses the official MCP Python SDK v2 in an isolated environment and an in-memory transport. It tests overlapping handlers, bounded admission, overload rejection, retry, idempotency, and cancellation using synthetic tasks.

## Safety and scope

- No GUI, remote MCP endpoint, PDK, foundry data, Tidy3D simulation, FlexCompute, paid simulation, or paid cloud resource is used.
- The model's paid job is a finite authorization-gate fixture only; it does not invoke paid work.
- Numerical production resource limits remain unset pending representative workload measurements.
- CI artifacts are evidence for the exact commit and finite model configuration only.

## Next evidence gates

1. Review TLC output and any counterexample before treating the model as accepted.
2. Add tenant identity and per-tenant quotas/fairness as a separate model extension.
3. Test persistent-ledger recovery and worker isolation with local fault-injection harnesses.
4. Profile real, non-paid EIS workloads (Lean, PhotonForge, KLayout) before setting resource envelopes.
5. Build cost/energy estimates from measured workload profiles; keep paid simulation behind explicit approval.
