# EIS CONDUCTOR async scale and recovery experiment

**Status:** experimental; system specification remains DRAFT and is not frozen.  
**Branch:** `eis-conductor-async-scale-001`

## Purpose

Keep the scheduler benchmark and the finite-state recovery model as separate evidence dimensions. The benchmark measures a synthetic in-memory async tool service. TLC explores a bounded abstract job lifecycle. Neither establishes production cloud capacity, physical design correctness, or VLPI performance.

## Formal model

- `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/EISConductor.tla` is the original lifecycle sketch.
- `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/EISConductorRecovery.tla` is the expanded bounded model checked by CI.
- The recovery model includes bounded queue/concurrency/CPU reservations, worker loss, bounded retries, retry requeue, completion, duplicate completion delivery, queued/running cancellation, and paid-job dispatch authorization.
- Paid dispatch requires approval and budget authorization bound to the same operation and input digest.
- TLC checks the finite instance in `EISConductorRecovery.cfg`.

The model is an abstraction, not a production implementation proof. The checked finite instance does not establish distributed consensus, durable storage behavior, tenant isolation, cloud autoscaling, fairness, or linearizability.

## Latest verified CI evidence

- Workflow run: [#12 — success](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47666189584)
- Commit: `4d834e083a370b36c0a7ea9c56cc39d475e4cff1`
- TLC: model checking completed with no error; 534 states generated, 169 distinct states, 0 remaining; complete graph depth 15.
- The same run completed the async benchmark and uploaded TLC log/checksum plus benchmark artifacts.
- Detailed model-check record: `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/MODEL-CHECK-RESULT-001.md`.

## Async benchmark

The benchmark uses the official MCP Python SDK v2, pinned at `mcp==2.3.0`, in an isolated environment and an in-memory transport. It tests overlapping handlers, bounded admission, overload rejection, retry, idempotency, and cancellation using synthetic tasks.

Latest run #12 observations:
- Active handler cap: 8; observed maximum: 8.
- Admission cap: 64; overload probe: 80 offered, 64 accepted, 16 rejected.
- At offered concurrency 64: 234.439 synthetic jobs/s; p50 latency 131.707 ms; p95 latency 239.802 ms.
- Idempotency, retry, cancellation, and backpressure checks passed.
- Process peak RSS: 81,313,792 bytes.

These are runner-local synthetic measurements, not cloud capacity, production SLOs, or representative EIS workload profiles.

## Safety and scope

- No GUI, remote MCP endpoint, PDK, foundry data, Tidy3D simulation, FlexCompute, paid simulation, or paid cloud resource is used.
- The model's paid job is a finite authorization-gate fixture only; it does not invoke paid work.
- Numerical production resource limits remain unset pending representative workload measurements.
- CI artifacts are evidence for the exact commit and finite model configuration only.

## Next evidence gates

1. Review the finite model and its abstraction boundary; do not freeze the specification based on this run alone.
2. Add tenant identity, per-tenant quotas, fairness, and starvation properties as a separate model extension.
3. Test persistent-ledger recovery and worker isolation with local fault-injection harnesses.
4. Profile real, non-paid EIS workloads (Lean, PhotonForge, KLayout) before setting resource envelopes.
5. Build cost/energy estimates from measured workload profiles; keep paid simulation behind explicit approval.
