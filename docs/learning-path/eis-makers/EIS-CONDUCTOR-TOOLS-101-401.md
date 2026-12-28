# EIS-CONDUCTOR-TOOLS-101-401 — From GitHub maker to workflow integrator

## Maker 101 — Work in the open repository

**First practical activity:** [EIS-GITHUB-LEARNER-WORKSPACE-001](EIS-GITHUB-LEARNER-WORKSPACE-001.md). Learners use a fork/workspace they control, run the exact prescribed test through GitHub Actions or the equivalent local command, and compare an LLM's claims with source and execution evidence. Forks of public repositories are public by default; private learner work belongs in an appropriately private workspace. No pull request to EIS upstream is required.

**Goal:** become comfortable making a small, reviewable contribution.

- GitHub concepts: repository, fork, branch, commit, issue, pull request, review.
- Repository navigation: README, docs, source, schemas, tests, workflows, artifacts.
- Git basics: status, diff, log, add, commit, fetch, pull, push, branch.
- Safe contribution: work on a branch; never force-push or modify protected branches without authorization.
- Evidence basics: source revision, exact command, exit status, logs, output files, SHA-256.
- Security basics: secrets, least privilege, public/private data, license boundaries.

**Checkpoint:** independently fork, change, test, and submit a small documentation or test contribution.

## Maker 201 — Operate engineering tools reproducibly

**Goal:** run tools and understand what their results establish.

- Terminal and filesystem basics; paths, environment variables, processes, exit codes.
- Python scripts, virtual environments, dependencies, deterministic tests.
- JSON, JSON Schema, YAML, CSV, and machine-readable manifests.
- CI basics: workflow triggers, jobs, runners, logs, artifacts, status checks.
- Artifact handling: file identity, hashes, manifests, provenance, retention.
- Debugging: reproduce, isolate, inspect, change one variable, rerun, preserve failure.
- Photonics tool introduction: KLayout concepts, layout databases, layers, cells, instances, ports, technology files.

**Checkpoint:** reproduce a small model and test suite in a clean environment, then provide a manifest another maker can use.

## Maker 301 — Understand and use Conductor

**Goal:** understand how EIS coordinates independent workers and services.

- Architecture: Conductor versus specialist workers versus model providers versus MCP.
- Contracts: task identity, input/output schemas, preconditions, acceptance criteria.
- Identity and authorization: principals, scopes, least privilege, credential separation.
- Lifecycle: assignment, acceptance, execution, completion, verification, review, preservation.
- Asynchronous operation: task handles, notifications, polling fallback, timeouts, cancellation.
- Reliability: idempotency, retries, duplicate delivery, leases, fencing tokens, crash recovery.
- Evidence custody: immutable artifact references, digests, provenance, receipts, audit history.
- Verdict discipline: ACCEPT / REJECT / INCONCLUSIVE at the machine-evidence layer; human acceptance remains separate.
- Adversarial thinking: stale worker, cross-learner access, changed rubric, duplicate submission, forged receipt, missing artifact.
- MCP: tools, resources, prompts, transports, client/server roles, capability discovery, and protocol conformance. MCP is an interface protocol, not a database, agent identity system, or complete orchestrator.

**Checkpoint:** design and test a synthetic multi-step task contract with two principals, an adversarial access attempt, duplicate delivery, and a verifiable completion receipt. Do not use production credentials or live external write services.

## Maker 401 — Integrate an open PIC workflow

**Goal:** coordinate an actual engineering workflow while respecting specialist and technology boundaries.

- Intent and specification intake.
- Review the photonics model, port map, and constraints.
- Netlist and technology mapping.
- KLayout/SiEPIC project structure and reproducible environment.
- Geometry checks and DRC scope.
- Extracted connectivity and intended-netlist comparison.
- Simulation and independent reference comparison.
- Evidence bundle, review, and lifecycle preservation.
- Controlled PDK boundary and licensing.
- Human review and explicit advancement authorization.

**Checkpoint:** complete the open MZI maker project or an equivalent approved PIC task. A PASS is limited to the checks actually run; do not infer fabrication readiness or measured physical correctness.

## Skills matrix

| Skill | 101 | 201 | 301 | 401 |
|---|---:|---:|---:|---:|
| GitHub and Git | Use | Reproduce | Coordinate | Integrate |
| Terminal/Python | Basic | Reproducible | Automate bounded tasks | Toolchain |
| JSON/schema | Read | Validate | Contract design | Evidence interfaces |
| CI | Read status | Run/debug | Gate orchestration | Multi-stage workflow |
| Hashes/provenance | Understand | Generate | Bind receipts | Preserve evidence |
| MCP | Awareness | Inspect | Use/test interfaces | Integrate specialist services |
| Conductor | Concept | Task record | Lifecycle/recovery | PIC workflow |
| KLayout/SiEPIC | Awareness | Inspect | Task interface | Use/verify |
| Physics | Respect specification | Interpret expected results | Escalate domain issues | Collaborate with specialist |

## Delivery philosophy

The learner should progress from **user of tools → reproducible maker → workflow contributor → system integrator**.

Do not make every learner study every layer to research depth. Teach the minimum knowledge needed to perform the task safely and recognize when specialist judgment is required. Keep deeper physics, formal methods, and process engineering available as specialist pathways.
