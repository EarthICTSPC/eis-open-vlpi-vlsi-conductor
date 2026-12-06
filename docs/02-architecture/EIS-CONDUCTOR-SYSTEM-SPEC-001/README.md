# EIS-CONDUCTOR-SYSTEM-SPEC-001

**Version:** 0.1.0  
**Status:** DRAFT — for engineering review; not frozen  
**Owner:** Earth ICT, SPC (EIS)  
**Implementation branch:** `eis-conductor-async-scale-001`

## 1. Purpose

Specify a cloud-capable, asynchronous, requirements-governed CONDUCTOR for constructing, evaluating, validating, and recording photonic/electronic design candidates. It must support a broad workload range—from small educational exercises to very large VLPI jobs and a small number of massive VLPI–VLSI co-design campaigns—without allowing workload size to bypass correctness, evidence, budget, or authorization gates.

The CONDUCTOR is the control plane and governance system. It is not a GUI, a layout editor, a simulator, a PDK, or an LLM. It schedules and coordinates specialized workers and tools.

## 2. Foundational principles

1. **Requirements before construction.** Every job starts from a versioned, machine-readable requirement and constraint set.
2. **Correctness is layered.** Mathematical/contract checks, construction checks, geometry checks, DRC/LVS, simulation, and physical qualification are distinct evidence classes.
3. **Async by design; bounded by policy.** Concurrency is permitted only within explicit per-tenant, per-job, per-tool, and global resource limits.
4. **No unbounded queues.** Admission control and backpressure are mandatory.
5. **Idempotent execution.** Retries must not silently duplicate paid, stateful, or irreversible work.
6. **Evidence is first-class.** Every result records inputs, versions, parameters, environment, logs, outputs, provenance, and evidence classification.
7. **Unknown remains unknown.** A missing result is never promoted to a pass.
8. **Human authorization gates consequential work.** Paid simulation, foundry data access, release, and fabrication handoff require explicit policy authorization.
9. **No GUI dependency.** The system must operate through APIs, manifests, CI, and headless workers.
10. **Cost and energy are governed resources.** Workloads carry budgets and record actual resource consumption where measurable.

## 3. Workload classes

These are service classes, not claims about fixed hardware sizing. Limits are policy-configured and measured before production use.

| Class | Typical workload | Scheduling posture | Isolation |
|---|---|---|---|
| EDU-SMALL | Teaching examples, small Python/Lean checks, tiny synthetic layouts | Shared pool, low queue priority, strict per-user quotas | Tenant namespace and job sandbox |
| EDU-MEDIUM | Parameter sweeps, modest verification batches, multi-file builds | Shared pool with bounded parallelism | Per-job process/container limits |
| COM-LARGE | Very large VLPI exploration, broad candidate sets, many construction/verification tasks | Dedicated queue, admission-controlled fan-out, checkpointing | Dedicated job namespace and worker pool |
| CODESIGN-MASSIVE | Few concurrent VLPI–VLSI campaigns spanning multiple toolchains and large data | Reserved capacity, explicit approval, staged execution | Dedicated tenant/project boundary; isolated workers and data plane |

A job declares a class, but the scheduler independently validates requested resources and policy. A requester cannot obtain elevated limits merely by labelling a job COM-LARGE.

## 4. Logical architecture

- **Submission/API:** accepts signed or authenticated job manifests; validates schema, tenant, class, deadline, budget, and authorization.
- **Policy/admission controller:** checks quotas, resource estimates, queue capacity, tool permissions, data classification, and approvals.
- **Durable job ledger:** authoritative state, idempotency keys, attempts, leases, cancellation, lineage, and audit events.
- **Async scheduler:** bounded queues, fair-share policy, priority classes, backpressure, deadline handling, and placement.
- **Worker pools:** isolated, versioned workers for Lean/formal checks, Python, PhotonForge construction, KLayout inspection, DRC/LVS adapters, simulation adapters, and reporting.
- **MCP tool gateway:** exposes typed tools and async execution interfaces; tool servers are isolated by dependency/runtime requirements. MCP is a protocol boundary, not the durable job ledger or authorization authority.
- **Artifact/evidence store:** immutable, content-addressed outputs and manifests with retention and access policy.
- **Observability/accounting:** queue and execution latency, throughput, resource use, retries, failures, cost, and energy where available.
- **Human approval interface:** approval/rejection of gated actions; this need not be a GUI design environment.

## 5. Job lifecycle

`SUBMITTED → VALIDATING → QUEUED → DISPATCHED → RUNNING → {SUCCEEDED, FAILED, CANCELLED, TIMED_OUT}`

Additional transitions:
- `VALIDATING → REJECTED`
- `QUEUED → CANCELLED`
- `DISPATCHED/RUNNING → CANCELLING → CANCELLED`
- `FAILED/TIMED_OUT → RETRY_QUEUED` only when retry policy permits.

A terminal state is immutable. A retry is a new attempt under the same logical job ID, with a unique attempt ID. The ledger retains all attempts.

## 6. Initial requirements

### Functional
- FR-001: Accept a versioned job manifest with tenant, project, workload class, inputs, toolchain constraints, resource request, deadline, budget, and idempotency key.
- FR-002: Validate manifests and reject unknown or unauthorized tool operations before dispatch.
- FR-003: Schedule asynchronous jobs across bounded queues and worker pools.
- FR-004: Enforce tenant, project, job, tool, and global concurrency limits.
- FR-005: Apply backpressure when queue or resource capacity is exhausted.
- FR-006: Support cooperative cancellation and record cancellation outcome.
- FR-007: Retry only policy-approved failures with bounded attempts and backoff.
- FR-008: Deduplicate submissions by idempotency key and immutable input digest.
- FR-009: Preserve job/attempt lineage and immutable evidence references.
- FR-010: Export machine-readable results and human-readable summaries.
- FR-011: Keep MCP server/tool versions and execution environment metadata in evidence.
- FR-012: Permit workload-specific worker images and dependency isolation.

### Non-functional
- NFR-001: No unbounded in-memory or durable queue growth; admission must be bounded.
- NFR-002: Fairness: one tenant/job cannot starve all other eligible work.
- NFR-003: Isolation: untrusted job code cannot access host credentials, other tenants, or unrestricted network by default.
- NFR-004: Reliability: worker loss must not silently mark a job successful.
- NFR-005: Reproducibility: every result identifies exact source, input, tool, and environment versions.
- NFR-006: Observability: report queue wait, service time, end-to-end latency, throughput, concurrency, failures, retries, cancellations, and resource peaks.
- NFR-007: Cost controls: hard budget checks before paid operations and usage reconciliation after execution.
- NFR-008: Security: least privilege, secret isolation, tenant boundaries, artifact access controls, and audit trails.
- NFR-009: Portability: worker execution is container/image based where practical; avoid dependence on a particular cloud provider.
- NFR-010: Graceful degradation under overload; reject/defer rather than silently exceed resource limits.

## 7. Resource model

Each job requests and is charged against a resource vector, not a single vague “size” number:

- CPU cores / CPU time
- Memory request and peak
- GPU/accelerator type, count, and time (optional)
- Ephemeral disk and persistent artifact storage
- Network egress and data-transfer class
- Worker slots and tool-specific concurrency
- Wall-clock deadline
- Paid compute credits / monetary budget
- Energy use and carbon-intensity metadata when available

The scheduler must distinguish **requested**, **reserved**, **observed**, and **billed** values. Unknown values remain null. Resource classes and numerical limits must be established from benchmark evidence and cloud price/capacity measurements—not invented in this draft.

## 8. Initial cloud deployment hypothesis

Use a provider-neutral logical design:
- stateless API/control services;
- durable database for job state and idempotency;
- durable queue or broker with explicit capacity and visibility/lease semantics;
- autoscaled, isolated worker pools;
- object storage for artifacts;
- metrics/logging/tracing pipeline;
- separate secrets/KMS boundary;
- optional dedicated high-memory/GPU pools for large co-design jobs.

EDU jobs should use low-cost shared workers with quotas and fair-share. COM-LARGE should use a separate queue and autoscaled pool with bounded fan-out. CODESIGN-MASSIVE should use reserved, isolated capacity and staged admission. Do not size production clusters until workload distributions and benchmark curves exist.

## 9. Formal invariants (initial contract)

- INV-001 **Bounded concurrency:** active jobs per tenant, project, job, tool, and globally never exceed configured limits.
- INV-002 **Bounded admission:** queued plus reserved work never exceeds configured queue/admission capacity.
- INV-003 **No duplicate effect:** one idempotency key plus input digest cannot cause duplicate committed side effects.
- INV-004 **Terminal immutability:** terminal jobs cannot transition to another state.
- INV-005 **Cancellation safety:** cancelled work cannot later commit success for the same attempt.
- INV-006 **Evidence completeness:** SUCCEEDED requires all mandatory outputs and provenance records.
- INV-007 **Authorization:** gated operations cannot start without a valid approval bound to the exact operation/input digest/budget.
- INV-008 **Budget safety:** a paid operation cannot be admitted if its authorized budget is absent or insufficient.
- INV-009 **Tenant isolation:** a job cannot read or mutate another tenant's private inputs, state, secrets, or artifacts.
- INV-010 **Truthful status:** tool success alone cannot imply design correctness, DRC/LVS pass, simulation qualification, or fabrication readiness.

These are normative targets for the formal model. This draft does not claim they are yet formally proved.

## 10. Evidence and status semantics

Every claim must carry an evidence type such as `SOURCE_REPORTED`, `MEASURED`, `SIMULATED`, `FORMALLY_PROVED`, `NUMERICALLY_TESTED`, `ASSUMED`, or `UNKNOWN`. A worker exit code is execution evidence, not engineering qualification. A green workflow is not a foundry signoff.

## 11. Security and trust boundaries

- Treat submitted code, manifests, model outputs, and MCP tool responses as untrusted data.
- Workers receive short-lived, scoped credentials only when necessary.
- Default deny network egress; allowlist tool endpoints by policy.
- Do not place secrets in prompts, logs, artifacts, or public CI.
- Separate public synthetic CI from private PDK/foundry execution.
- Sign or hash manifests and artifacts; retain audit events for approvals and state transitions.

## 12. Open design decisions

1. Durable queue and job-ledger technology.
2. Container orchestration and worker isolation model.
3. Tenant identity, authentication, and authorization integration.
4. Fair-share and priority scheduling algorithm.
5. Artifact storage, encryption, retention, and regional placement.
6. Cloud provider(s), regions, and data-residency requirements.
7. Energy/carbon accounting interfaces and accuracy class.
8. Worker image supply chain, signing, SBOM, and reproducible builds.
9. Formalization target: TLA+ state-machine model, Lean invariants, or both.
10. Production SLOs and class-specific numerical quotas, to be derived from benchmark and cost evidence.

## 13. Acceptance strategy

The specification advances only through evidence:
1. Async SDK concurrency acceptance (already demonstrated at two overlapping handlers).
2. Controlled load test with bounded concurrency, queueing, backpressure, cancellation, retries, idempotency, and resource telemetry.
3. State-machine/property tests for lifecycle and invariants.
4. Fault-injection tests for worker loss and duplicate delivery.
5. Cloud cost/performance tests before production sizing.
6. Human review and explicit freeze before production implementation.

## 14. Current evidence boundary

The successful PhotonForge/MCP CI run establishes a small native PCell construction/export test and two overlapping async MCP handlers. It does not establish throughput at scale, cloud capacity, production security, or any VLPI/VLSI design qualification.
