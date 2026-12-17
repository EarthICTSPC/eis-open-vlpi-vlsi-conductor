# EIS-AGENT-TASK-RESULT-CONTRACT-001

**Status:** DRAFT — repository contract for review  
**Version:** 0.1.0  
**Owner:** Earth ICT, SPC  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Scope:** Agent task assignment, execution, result reporting, evidence, and acceptance handoff.

## 1. Purpose

This contract defines the minimum interoperable envelope for work performed by an EIS agent, whether the worker is an LLM, deterministic program, compiler, simulator, measurement system, or human-operated service.

The EIS Conductor is the authority for task lifecycle, assignment, resource authorization, retries, cancellation, dependency scheduling, and acceptance routing. Agents are replaceable workers. An agent's self-reported success is not acceptance.

GitHub is the durable engineering record for versioned contracts, source, run metadata, evidence references, and decisions. Runtime state must not depend on an LLM conversation remaining available.

## 2. Normative language and evidence discipline

The terms MUST, MUST NOT, SHOULD, and MAY are normative.

Every material claim or artifact MUST be classified, as applicable, using the EIS evidence vocabulary:

- `SOURCE_REPORTED`
- `ASSUMED`
- `DERIVED`
- `FORMALLY_PROVED`
- `SIMULATED`
- `MEASURED`
- `QUALIFIED`
- `UNKNOWN`

These labels are not interchangeable. In particular, a successful process exit is not proof of correctness; a simulation is not a measurement; a measurement is not qualification without an acceptance rule.

## 3. Roles and authority

### 3.1 Human owner / HOTL

The authorized human owner sets objectives and constraints and approves actions requiring human authorization, including paid compute, external service expenditure, changes to protected contracts, and physical/fabrication commitments.

### 3.2 EIS Conductor

The Conductor MUST:
- assign stable task identities and immutable contract versions;
- validate task dependencies and required capabilities;
- enforce authorization, budget, concurrency, and resource limits;
- maintain durable task state and an append-only event history;
- handle timeout, cancellation, retry, duplicate delivery, and worker loss;
- validate result envelopes and evidence references;
- route results to deterministic acceptance checks and, where required, human review;
- preserve provenance and unresolved obligations.

The Conductor MUST NOT treat an agent narrative or confidence score as an acceptance proof.

### 3.3 Agents / workers

A worker MUST:
- execute only the assigned scope and authorized actions;
- identify its implementation/model/tool version where available;
- preserve input and output provenance;
- distinguish observations from assumptions and inferences;
- report partial completion and blockers honestly;
- return a structured result, including failure or inconclusive outcomes;
- avoid silently changing contract requirements or weakening acceptance criteria.

Workers MUST NOT authorize their own budget increases, redefine acceptance criteria, or mark physical qualification.

### 3.4 Acceptance authority

Acceptance is a separate decision from execution. It SHOULD be performed by deterministic validators (Lean, tests, schema checks, numerical checks, hash verification, DRC/LVS, or other declared evaluators) and independent evidence review. An LLM may assist triage but MUST NOT override a failed deterministic gate.

## 4. Task envelope

Every dispatched task MUST carry the following logical fields. Serialization format is implementation-defined in v0.1; a machine-readable JSON Schema is a subsequent implementation artifact.

| Field | Requirement | Meaning |
|---|---|---|
| `task_id` | REQUIRED | Globally unique, stable identifier; unchanged across retries. |
| `task_type` | REQUIRED | Declared operation class, e.g. prove, inspect, simulate, measure, compile, review. |
| `contract_id` | REQUIRED | Governing EIS contract identifier. |
| `contract_version` | REQUIRED | Immutable version/commit/digest of governing contract. |
| `objective` | REQUIRED | Bounded statement of requested work. |
| `inputs` | REQUIRED | Typed references to inputs and immutable content hashes where available. |
| `required_capabilities` | REQUIRED | Capability names and minimum versions/constraints. |
| `acceptance_criteria` | REQUIRED | Machine-checkable and/or explicitly human-reviewed completion conditions. |
| `dependencies` | REQUIRED | Predecessor task IDs; empty list if none. |
| `assigned_worker` | REQUIRED | Worker identity or capability-routed pool. |
| `authorization` | REQUIRED | Permitted actions, tools, external access, and approval references. |
| `resource_budget` | REQUIRED | Limits for time, compute, memory, credits/cost, concurrency and other relevant resources; use explicit units. |
| `deadline` | REQUIRED | Deadline or explicit no-deadline value, with timezone/clock basis. |
| `retry_policy` | REQUIRED | Maximum attempts, retryable failure classes, backoff policy, and idempotency rule. |
| `priority` | REQUIRED | Scheduling priority under Conductor policy. |
| `created_by` | REQUIRED | Human or system principal that created the task. |
| `created_at` | REQUIRED | Timestamp in an agreed UTC representation. |
| `correlation_id` | SHOULD | Links related tasks in a workflow/experiment. |
| `parent_task_id` | SHOULD | Parent task for decomposed work. |

Missing required fields MUST cause rejection before execution, not silent defaulting. A task that needs a paid service or physical action MUST include an authorization reference appropriate to that action.

### 4.1 Domain-specific task context

The canonical Task envelope remains the only task envelope. An optional `domain_context` field MAY carry a versioned domain profile without redefining the generic task lifecycle, authorization, budget, or identity fields. The KKA/VRT profile is identified by `EIS-KKA-VRT-TMSA-001` and references its governing operator contract `EIS-KKA-VRT-OPERATOR-CONTRACT-001` version `0.1`. It MUST retain the pinned workload, source commit, diagnostic target, requested gate, rights-clearance state, and no-spend/no-hardware policy. Generic `authorization.permissions` and `approval_refs` remain authoritative; domain context cannot grant permissions.

## 5. Task lifecycle

The Conductor owns the canonical lifecycle:

`PROPOSED → VALIDATED → READY → ASSIGNED → RUNNING → RESULT_RECEIVED → ACCEPTANCE_PENDING → ACCEPTED`

Non-success terminal or holding states include:

- `REJECTED`: task envelope or authorization invalid.
- `BLOCKED`: dependency, capability, resource, or external prerequisite unavailable.
- `CANCELLED`: cancellation accepted; outstanding work disposition recorded.
- `TIMED_OUT`: deadline exceeded under declared clock policy.
- `FAILED`: execution failed.
- `INCONCLUSIVE`: execution completed but evidence does not decide acceptance.
- `REJECTED_RESULT`: result envelope or acceptance checks invalid.

A worker may report its local execution state, but MUST NOT directly mutate the canonical task state. State transitions MUST be validated and recorded by the Conductor.

## 6. Result envelope

Every worker response MUST include a result envelope, including on failure.

| Field | Requirement | Meaning |
|---|---|---|
| `task_id` | REQUIRED | Exact task identity being answered. |
| `attempt_id` | REQUIRED | Unique execution-attempt identity. |
| `worker_id` | REQUIRED | Actual worker/service identity. |
| `worker_version` | REQUIRED | Model, code, package, firmware, or service version where available. |
| `status` | REQUIRED | `SUCCEEDED`, `FAILED`, `BLOCKED`, `INCONCLUSIVE`, or `CANCELLED`. |
| `started_at`, `finished_at` | REQUIRED | Timestamps with clock basis. |
| `outputs` | REQUIRED | Typed output references, content hashes, and media types; empty if none. |
| `evidence` | REQUIRED | Evidence records supporting each acceptance-relevant claim; may be empty only with an explanation. |
| `provenance` | REQUIRED | Input hashes, source revisions, toolchain/environment identity and transformations. |
| `assumptions` | REQUIRED | Explicit assumptions; empty list if none. |
| `uncertainties` | REQUIRED | Known uncertainty, limitations and unverified claims; empty list if none. |
| `resource_usage` | REQUIRED | Actual elapsed time, compute, memory, credits/cost and other measured usage with units. |
| `unresolved_obligations` | REQUIRED | Remaining work or proof/measurement obligations; empty list if none. |
| `failure` | CONDITIONAL | Error class, message, logs/artifact references, retryability and partial-work disposition. |
| `recommendation` | OPTIONAL | Suggested next action; advisory only. |

A result MUST NOT claim success if the requested output is absent, if required evidence is missing, or if the worker did not execute the assigned operation. Partial outputs MUST be labeled partial.

### 6.1 Domain-specific result context

The canonical Result envelope MAY carry a matching `domain_context` profile that echoes the Task's profile, operator-contract version, workload, pinned source revision, diagnostic target, and requested gate. KKA-specific operator dispositions, SoftMax-boundary audit references, observable definition, and comparison status belong in this extension and its hash-linked evidence records. The worker-reported `status` remains separate from the Conductor's acceptance decision; a worker's `SUCCEEDED` status MUST NOT imply `ACCEPT`.

## 7. Evidence record

Each acceptance-relevant evidence item SHOULD include:

- `evidence_id` and evidence type;
- claim or requirement supported;
- EIS evidence classification;
- source/task/attempt identity;
- artifact URI and cryptographic digest;
- tool, tool version, configuration and environment;
- input/source hashes;
- timestamp and clock basis;
- units, reference planes, uncertainty and operating domain where applicable;
- validator and validation result, if checked;
- limitations and unresolved assumptions.

Evidence MUST be immutable or versioned. A mutable URL alone is not a sufficient reproducibility reference.

## 8. Idempotency, concurrency, cancellation and retries

- `task_id` remains stable across retries; `attempt_id` changes for each attempt.
- Side-effecting operations MUST use an idempotency key or a reconciliation protocol before retry.
- Duplicate result delivery MUST NOT cause duplicate acceptance, credit return, publication, billing, or physical action.
- The Conductor MUST record worker leases/heartbeats or an equivalent liveness mechanism for long-running work.
- Cancellation is a request until acknowledged. The Conductor MUST reconcile in-flight side effects and artifacts before declaring cancellation complete.
- Parallel tasks MUST declare shared-resource constraints and concurrency limits.
- A retry MUST use the same governing contract version unless an explicit new task is created against a new version.

## 9. Authorization and resource governance

The task envelope MUST distinguish:
1. permission to inspect/read;
2. permission to modify repository artifacts;
3. permission to execute compute or simulation;
4. permission to incur paid cost;
5. permission to interact with physical equipment or external systems;
6. permission to publish, merge, release, or qualify.

These permissions are not implied by one another. The Conductor MUST enforce budgets before dispatch and reconcile actual usage after completion. Budget exhaustion MUST stop or block further work; workers cannot self-authorize additional spend.

## 10. Domain-specific guardrails

### 10.1 Lean and formal methods

A formal-methods task MUST identify the exact source revision, Lean/toolchain version, imports/dependencies, theorem/definition scope, and build/test command. Results MUST distinguish parsing, elaboration, compilation, theorem proof, and full-project CI. A theorem is `FORMALLY_PROVED` only when the declared proof artifact builds under the declared environment and its assumptions are recorded.

### 10.2 KKA and no-electronic-SoftMax rule

For an EIS attention path adopting Tian-style Kramers–Kronig attention (KKA), the Conductor MUST NOT insert a conventional electronic SoftMax node, SoftMax token, or mandatory electronic SoftMax post-operation during lowering.

The KKA operator is a distinct mathematical operator. Its operand roles/shapes, amplitude–phase encoding, nonlinear transfer relation, interference/readout observable, output semantics, approximation relation and quality criteria MUST be supplied by its operator contract. This rule does not claim exact numerical equivalence to conventional SoftMax attention and does not itself prove optical physics.

Generic post-operations MAY be included only when required by the selected workload/operator contract and explicitly justified. For VRT/REDS4, replacing conventional attention with KKA requires end-to-end reconstruction-quality validation; no PSNR/SSIM preservation may be inferred from the absence of SoftMax.

### 10.3 Photonic simulation and measurement

A simulation task MUST identify model assumptions, geometry/mesh/material/configuration, solver/version, convergence criteria, and cost budget. Simulation evidence MUST remain `SIMULATED`. Measurement tasks MUST include instrument identity/calibration, reference planes, operating conditions, uncertainty and raw-data references. Neither simulation nor measurement alone automatically grants `QUALIFIED`.

### 10.4 PIC/VLSI lowering and fabrication

A lowering task MUST identify target PDK/process/design rules, interface contract, tool versions, and required DRC/LVS/connectivity/export checks. A successful layout export is not fabrication qualification. No process node, geometry, pin map or device parameter may be invented to fill missing source data; unresolved values remain `UNKNOWN` or explicit parameters.

## 11. Acceptance decision

The Conductor MUST evaluate each acceptance criterion independently and produce one of:

- `ACCEPT`: all mandatory criteria passed with sufficient evidence.
- `REJECT`: one or more mandatory criteria failed.
- `INCONCLUSIVE`: evidence is missing, ambiguous, outside its operating domain, or insufficient to decide.
- `WAIVED`: only where an authorized human waiver is explicitly recorded, scoped, justified and versioned; a waiver does not convert missing evidence into proof.

The acceptance record MUST identify evaluator/version, criteria, evidence IDs, result, rationale, timestamp and any waiver authority. Worker status `SUCCEEDED` is not equivalent to acceptance `ACCEPT`.

## 12. Minimum first implementation

The first runtime implementation SHOULD be deliberately small and deterministic:

1. Validate task and result envelopes against a versioned schema.
2. Persist task state and append-only transition events.
3. Enforce dependency readiness, worker capability match and authorization/budget checks.
4. Support asynchronous dispatch, attempt IDs, leases, timeout and cancellation.
5. Deduplicate result delivery and side effects.
6. Run declared deterministic acceptance commands and attach logs/artifact hashes.
7. Emit `ACCEPT`, `REJECT`, or `INCONCLUSIVE`; never infer acceptance from prose.

Initial agent integrations SHOULD start with read-only repository inspection and bounded Lean build/test tasks. Paid simulation, physical equipment, publication, merge and fabrication actions remain separately authorized.

## 13. Explicit non-goals

This contract does not itself implement an agent runtime, MCP transport, JSON Schema, scheduler, database, proof engine, optical device, VLSI controller, or physical calibration. It does not establish that any listed agent is deployed or operational. Those require separate implementation and acceptance evidence.

## 14. Open implementation decisions

The following are intentionally not invented in v0.1 and must be resolved before production deployment:

- canonical serialization and schema versioning (JSON Schema or equivalent);
- task/event persistence backend and append-only audit mechanism;
- worker identity and capability registry;
- lease/heartbeat and clock semantics;
- secret and credential handling;
- resource accounting and budget units per provider;
- artifact storage, retention and content-addressing policy;
- MCP transport and async callback execution semantics;
- deterministic evaluator registry and policy for human review;
- task priority/fairness policy and overload behavior;
- authorization model for merge, release, paid simulation and physical actions.

## 15. Initial acceptance checklist for this contract

- [ ] Task envelope fields and required/optional status reviewed.
- [ ] Result envelope supports success, failure, blocked and inconclusive outcomes.
- [ ] Stable task identity and per-attempt identity are distinct.
- [ ] Conductor is the sole authority for canonical lifecycle transitions.
- [ ] Authorization and budget are checked before dispatch.
- [ ] Evidence records preserve provenance, hashes, units and uncertainty.
- [ ] Duplicate delivery and retry semantics prevent duplicate side effects.
- [ ] Deterministic acceptance is separate from worker self-report.
- [ ] KKA no-electronic-SoftMax guardrail is explicit.
- [ ] Domain-specific Lean, photonic, measurement and PIC/VLSI guardrails are explicit.
- [ ] Open implementation decisions are assigned before production use.

---
**End of draft contract.**
