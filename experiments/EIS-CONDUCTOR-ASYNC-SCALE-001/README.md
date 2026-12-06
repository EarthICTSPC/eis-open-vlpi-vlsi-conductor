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

## Multi-tenant scheduling model

- `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/EISConductorTenantFairness.tla` and its CFG model a bounded two-tenant round-robin scheduler.
- GitHub Actions run [#18 — success](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47673221996) checked the model: 1,321 states generated, 450 distinct states, 0 remaining, depth 14; all configured invariants and both tenant queue-progress properties passed under weak fairness.
- The fixture has two jobs per tenant, global active limit 2, global queue limit 4, per-tenant active limit 1, and per-tenant queue limit 2.
- Detailed result and limits: `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/TENANT-FAIRNESS-RESULT-001.md`.

This is not weighted fair queuing or a production scheduler. The strict per-tenant active cap can leave capacity idle when only one tenant has work. The next model should evaluate work-conserving weighted scheduling, controlled borrowing, priority classes, aging, and bounded waiting.

## Work-conserving weighted scheduler experiment

- `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/EISConductorWeightedScheduler.tla` and its CFG test a bounded two-tenant weighted-ticket scheduler (A=2, B=1), with global active/queue bounds and no rigid per-tenant active cap.
- GitHub Actions run [#23 — success](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47675033630) checked the model: 2,263 states generated, 800 distinct states, 0 remaining, depth 16; all configured invariants and both tenant queue-progress properties passed under weak fairness.
- Detailed result and limitations: `formal/EIS-CONDUCTOR-SYSTEM-SPEC-001/WEIGHTED-SCHEDULER-RESULT-001.md`.
- This is a finite weighted-round-robin experiment, not WFQ/DRR, not a wall-clock fairness guarantee, and not a production scheduler. The 2:1 weights are fixture values only.

## Federation architecture draft

- `docs/02-architecture/EIS-CONDUCTOR-FEDERATION-001/README.md` records the principle of autonomous, geopolitically and organizationally located CONDUCTOR instances.
- The draft separates MCP transport from identity, trust, authorization, local policy, durable state, and audit. It treats GitHub as a catalyst for open specifications and conformance evidence, not a mandatory runtime hub.
- This architecture note is a separate DRAFT. No federation endpoint, peer trust, remote execution, or data transfer is implemented.

## Policy profiles and external technical communities

- Draft policy contract: `docs/02-architecture/EIS-CONDUCTOR-POLICY-PROFILE-001/README.md`.
- EIS principle: required security properties are invariants; encryption mechanisms, cipher-suite allowlists, key custody, rotation, identity providers, execution jurisdictions, data residency, and other operator-specific values are versioned parameters.
- A parameter is not a security waiver. No silent downgrade; incompatible or unknown required profiles fail closed or require local human review. Each peer makes its own decision and records the effective profile with the job evidence.
- External technical channels complement, but do not replace, EIS GitHub as the canonical record:
  - Tidy3D Community Library for sanitized public notebooks and reproducible examples.
  - `flexcompute/tidy3d` GitHub Issues for client-library bugs and feature requests.
  - `flexcompute/tidy3d` GitHub Discussions for questions, feedback, and design exchange.
  - FlexCompute Technical Support / office hours for vendor support, account-specific questions, and confidential matters.
- Do not publish credentials, account identifiers, private PDK/foundry data, proprietary layouts, unpublished IP, customer data, or confidential simulation inputs in public community submissions. Review the destination's terms before publishing.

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
2. Extend tenant scheduling from strict round-robin quotas to a work-conserving weighted policy; test borrowing, priority, aging, and bounded waiting.
3. Test persistent-ledger recovery and worker isolation with local fault-injection harnesses.
4. Profile real, non-paid EIS workloads (Lean, PhotonForge, KLayout) before setting resource envelopes.
5. Build cost/energy estimates from measured workload profiles; keep paid simulation behind explicit approval.
