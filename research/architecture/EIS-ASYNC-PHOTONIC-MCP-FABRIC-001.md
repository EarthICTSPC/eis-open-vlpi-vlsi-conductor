# EIS-ASYNC-PHOTONIC-MCP-FABRIC-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — architecture proposal; not an implementation or conformance claim  
**Created:** 2026-12-23  
**Repository:** EarthICTSPC/eis-open-vlpi-vlsi-conductor

## 1. Purpose

Define the asynchronous-first operating architecture for the EIS Open Photonic Engineering Knowledge Commons.

EIS coordinates a distributed community of specialist contributors: AI agents, software services, formal provers, EDA workers, simulation services, university laboratories, and human experts. These contributors may have different models, tools, data, expertise, execution environments, and availability.

EIS does not require every language model or contributor to implement MCP natively. EIS requires every participating specialist service to be accessible through a defined, documented, testable interface. An adapter may expose a non-MCP provider or human-operated service through an EIS-compatible interface without pretending that the underlying model itself is an MCP client.

The architecture is asynchronous-first: a requester submits a bounded assignment, receives an acknowledgement and durable task identity, and can continue other work while the specialist executes. The requester later receives a completion or state-change notification where supported, or retrieves status and results through polling. Returned artifacts are independently evaluated before EIS acceptance.

## 2. Institutional principle

> **Assign. Execute. Notify. Verify. Preserve.**

The requester must not be required to remain connected to the specialist's session for the full duration of an engineering assignment.

EIS separates:
- **Knowledge ownership:** specialist knowledge may remain distributed across providers, repositories, laboratories, and contributors.
- **Task coordination:** EIS contracts and Conductor coordinate work and dependencies.
- **Artifact custody:** deliverables are identified, hashed, versioned, and preserved.
- **Evidence authority:** the producer's assertions are not acceptance; independent checks determine evidence status.
- **Human authority:** EIS human governance retains approval and release authority.

## 3. Scope and non-goals

### In scope
- Asynchronous task submission and durable task identity.
- Independent specialist execution and task-state retrieval.
- Completion/state notifications where supported, with polling fallback.
- MCP-native and adapter-mediated specialist services.
- Task contracts, input identity, output artifact manifests, provenance, and evidence.
- Retry, idempotency, cancellation, timeout, lease, heartbeat, and recovery requirements.
- GitHub as the institutional source of truth for open contracts, schemas, source, reports, and accepted evidence references.
- Educational participation from secondary schools, technical schools, junior colleges, universities, independent researchers, and industry.

### Not implied
- MCP support by every model, application, provider, or plan.
- Guaranteed push notifications from every MCP server.
- Guaranteed persistence or crash recovery merely because an MCP task handle exists.
- Automatic trust in a provider, model, worker, tool, artifact, or self-reported result.
- Automatic EIS acceptance, design approval, foundry qualification, fabrication authorization, or tapeout authority.
- Central storage of every specialist's full knowledge corpus or active model context.

## 4. Architecture

The EIS fabric has five logical layers.

1. **Knowledge Commons** — GitHub repositories, curricula, specifications, schemas, source references, design records, and versioned evidence indexes.
2. **Specialist Services** — PIC/PDK, KLayout/SiEPIC, VLPI/topology, mathematics/Lean, simulation, measurement, documentation, and human laboratory services.
3. **Interface and Adapter Layer** — MCP servers and clients, MCP-to-provider adapters, job APIs, queue workers, and human-service adapters. Each adapter declares what it actually supports.
4. **Conductor** — task decomposition, dispatch, dependency management, durable ledger, leases, heartbeats, retry/recovery, artifact custody, and evidence gates.
5. **Evidence and Governance** — independent validation, provenance, machine-verifiable checks, human review, and GitHub preservation.

The specialist's complete knowledge base does not need to be copied into GitHub or into the requester's context. The service receives a bounded assignment and returns identified artifacts and evidence. EIS preserves enough source identity, provenance, and retrieval metadata to reproduce or independently inspect the work.

## 5. Asynchronous task lifecycle

A normal task follows this lifecycle:

1. **Prepared:** requester constructs a task contract and identifies inputs by immutable version, URI, commit, or content digest.
2. **Submitted:** Conductor submits the task to a specialist service.
3. **Acknowledged:** service returns a task identifier or a clear rejection. An HTTP success/acceptance response alone is not proof of completed execution.
4. **Working:** service executes independently. Progress may be exposed, but progress messages are not evidence of completion.
5. **Input required:** service requests additional information; the task remains identifiable and resumable.
6. **Terminal state:** completed, failed, cancelled, or expired/timed out according to the service contract.
7. **Notification or retrieval:** requester receives an event/notification where supported, or polls/retrieves status later.
8. **Artifact retrieval:** Conductor obtains outputs and verifies their digests, schema, task binding, and provenance.
9. **Independent validation:** required tests, formal checks, design-rule checks, extraction comparisons, simulation checks, or human review are performed.
10. **Preservation:** task record, source identity, artifact manifest, logs, validation results, and disposition are recorded in GitHub or referenced durable storage.

A task can complete successfully as an execution while its engineering result remains rejected, inconclusive, unverified, or awaiting human review.

## 6. MCP protocol alignment

MCP is an important interoperability protocol for exposing tools and resources, but MCP alone is not the complete EIS workflow or trust model.

The MCP Tasks extension is a protocol reference for long-running work. EIS implementations must pin the exact protocol revision and feature set they implement. The 2026-07-28 specification is a reference point for the Tasks extension; it must not be treated as proof that any particular provider or client supports it.

Reference: https://modelcontextprotocol.io/specification/2026-07-28/basic/utilities/tasks

Relevant distinctions:
- A task handle enables later identification and status/result retrieval.
- Polling is not the same as push notification.
- Subscription/event notification is available only where the relevant client and server capabilities are implemented and negotiated.
- Cancellation is a request; the actual terminal state and side effects must be recorded.
- Task protocol support does not by itself guarantee durable storage, crash recovery, exactly-once execution, idempotency, artifact custody, or EIS acceptance.

EIS should support three notification/retrieval modes:
- **Push/event:** server-initiated task-state or completion event, where supported.
- **Subscription:** client subscribes to supported task updates.
- **Polling/retrieval:** requester checks task state and fetches results later.

A service that only supports polling may still participate. Its limitation must be declared.

## 7. Participating service classes

A participating service may be:

### A. MCP-native service
The service exposes MCP tools/resources and explicitly declares supported protocol revisions, capabilities, and task semantics.

### B. Adapter-mediated model/provider
The underlying model need not be an MCP client. An EIS or provider-side adapter accepts a task through a documented interface, invokes the model, and returns status and artifacts. The adapter—not the model—is the MCP-facing service. The adapter must disclose provider/model identity when available and must not overstate model-native MCP capability.

### C. Engineering execution service
Examples include Python workers, Lean provers, KLayout/SiEPIC batch workers, simulation runners, CI systems, and artifact processors.

### D. Human or laboratory contributor
A human expert or university laboratory may receive a task through an agreed service interface and return an attributable report and artifacts. Human work is not represented as automated MCP execution unless it actually is.

All service classes use the same EIS task and artifact contracts, with service-specific capability declarations.

## 8. Minimum task contract

The canonical EIS task envelope remains governed by EIS-AGENT-TASK-RESULT-CONTRACT-001 and its EIS-AGENT-TASK-001 JSON Schema (currently under review on PR #161). This architecture does not define a competing task envelope. The following are additional asynchronous interoperability requirements; service-specific remote task identity and execution state belong in the specialist-service execution sidecar.

- task_id: stable EIS task identifier.
- task_contract_id and version.
- requester and authorized principal/service identity.
- specialist_service_id, provider, and model/build identity when exposed.
- created_at, deadline/expiry, and relevant timestamps.
- inputs: immutable source references, commit SHAs, versions, and/or content digests.
- requested_outputs: artifact types, schemas, and acceptance conditions.
- dependencies: prerequisite task IDs and required states.
- idempotency_key: scoped key for safe retry/deduplication.
- capability_profile: native MCP, adapter, polling, subscription, notification, execution, and artifact capabilities.
- status and append-only state-transition history.
- attempts, worker/lease identity, heartbeat, and recovery metadata where applicable.
- artifacts: names, media types, sizes, content digests, storage references, and task binding.
- execution_evidence: command/tool identity, environment, exit status, logs, and test records where applicable.
- provenance: source and transformation lineage.
- limitations and unresolved assumptions.
- validation: independent checks and their evidence.
- disposition: submitted, unverified, accepted, rejected, inconclusive, blocked, or human-review-required.

This list is a design requirement, not yet a published JSON Schema. A subsequent schema artifact must define types, required fields, enums, canonical serialization, and validation rules.

## 9. Reliability and recovery requirements

The EIS Conductor must not assume exactly-once execution from a remote service. Network failures can occur after a worker has started or completed but before the requester receives the response.

Required controls:
- Durable task ledger with append-only state transitions.
- Idempotent task intake and scoped idempotency keys.
- Lease/heartbeat semantics for worker ownership.
- Explicit distinction between retryable, terminal, and unknown outcomes.
- Recovery after requester disconnect, worker crash, server restart, and lost notification.
- Duplicate notification tolerance.
- Artifact digest verification and immutable artifact identity.
- Cancellation request/result distinction.
- Timeout and expiry policy.
- Reconciliation of remote task state against the EIS ledger.
- Failure-injection tests before production use.

If a completion notification is lost, the requester must still be able to recover the task and result through its durable identity and retrieval path. If a worker's outcome is unknown, Conductor must reconcile before unsafe re-execution or acceptance.

## 10. Artifact and evidence envelope

A specialist delivery is a submission, not an EIS verdict. Each artifact must be bound to:
- originating task ID and contract version;
- exact input identities;
- producer/service identity and declared environment;
- content digest and media/schema type;
- execution logs and exit status where applicable;
- tool and dependency versions;
- provenance and transformations;
- limitations and known omissions.

The Conductor may independently validate schema, hashes, tests, formal proofs, netlist equivalence, DRC/LVS, simulation records, or other task-specific requirements. A producer's self-assessment is recorded separately from examiner results.

No agent may self-issue EIS acceptance, approve a design, authorize fabrication, or override human governance.

## 11. Knowledge federation and scale

EIS is not required to own or centrally ingest every token in every specialist's knowledge base.

The commons maintains:
- canonical public specifications and contracts;
- repository and service directories;
- capability profiles;
- source and version references;
- artifact manifests and provenance;
- educational material and reproducible examples;
- indexes and retrieval metadata.

Specialists may maintain their own context, indexed corpora, private working memory, or external repositories, subject to access and licensing controls. Tasks should request only the relevant working set. Returned artifacts and evidence become part of the EIS record when their publication and custody are authorized.

Large GDS/OASIS files, simulation arrays, measurement datasets, and other binary artifacts may live in suitable artifact/object storage. GitHub retains source, contracts, manifests, hashes, references, and reproducibility instructions. Controlled or NDA material must not be copied into public repositories.

## 12. Security, trust, and permissions

- Least-privilege service credentials and scoped authorization.
- No secrets in task prompts, logs, public artifacts, or model context.
- Explicit allowlists for repositories, paths, actions, and external services.
- Read-only by default; write access granted only for a specific authorized task.
- No merge, approval, release, deployment, paid simulation, foundry, fabrication, or tapeout authority unless separately and explicitly authorized.
- Treat all remote results and artifact contents as untrusted until validated.
- Record provider terms, data handling, retention, and licensing constraints where relevant.
- Separate service authentication from engineering evidence and EIS acceptance.

## 13. Education and community pathway

The same task and evidence contracts should support:
- high-school introductory exercises;
- technical-school and junior-college applied projects;
- university coursework and research;
- independent open-source contributions;
- industry-sponsored problem statements;
- laboratory measurement and replication.

A learner should be able to submit a bounded task, receive asynchronous specialist assistance where available, inspect the returned artifacts, and learn to reproduce and challenge the result. Access tiers may differ, but the evidence standard should not be weakened for education.

## 14. Required conformance tests

A service is not declared EIS asynchronous-capable merely because it advertises MCP or tool calling. At minimum, test:

1. Capability discovery and protocol/version declaration.
2. Task submission and durable task identity.
3. Requester disconnect and later status retrieval.
4. Completion notification, if claimed.
5. Polling fallback when notification is unavailable or lost.
6. Result retrieval after task completion.
7. Input/output digest verification.
8. Duplicate submission and idempotency behavior.
9. Worker crash and server restart recovery.
10. Cancellation and race conditions.
11. Input-required/resume behavior where supported.
12. Artifact-to-task binding and provenance.
13. Unauthorized action rejection.
14. Independent verification separate from producer self-report.

Each test result must be labelled PASS, FAIL, BLOCKED, or NOT TESTED with its evidence. Unsupported features are disclosed, not inferred.

## 15. LLM and specialist onboarding

Every candidate contributor receives this document as the canonical institutional reference.

The contributor must:
1. Retrieve and read the exact version from EIS GitHub, or explicitly report that access is unavailable.
2. Record repository, branch/ref, commit SHA, document version, and retrieval time.
3. Separate model-native capabilities from application, adapter, connected-tool, and provider-plan capabilities.
4. Declare which asynchronous features it can actually demonstrate.
5. Identify unsupported features and required external configuration.
6. Propose a harmless read-only proof-of-capability test.
7. Make no repository writes or external actions without specific authorization.

A model that cannot access GitHub may still participate after receiving an authorized copy, but it must not claim to have read the canonical repository version. The supplied copy's version and digest must be recorded.

### Standard onboarding prompt

> You are being evaluated as a potential specialist contributor to the Earth ICT, SPC Open Photonic Engineering Knowledge Commons.
>
> Read research/architecture/EIS-ASYNC-PHOTONIC-MCP-FABRIC-001.md from EarthICTSPC/eis-open-vlpi-vlsi-conductor.
>
> Report the exact branch/ref, commit SHA, document version, and retrieval time. If you cannot retrieve the document, say so; do not reconstruct it from memory.
>
> Explain the EIS asynchronous-first operating model in your own words. Distinguish MCP protocol support from your model, application, adapter, and connected-tool capabilities.
>
> Declare whether you can demonstrate task submission, durable task identity, later status/result retrieval, polling, subscription/notification, cancellation, artifact creation, and execution evidence in this actual session. Mark each DEMONSTRATED, AVAILABLE_NOT_TESTED, NOT_AVAILABLE, or UNKNOWN.
>
> Propose one harmless read-only capability test. Do not request credentials, write to repositories, incur costs, or claim EIS acceptance.

## 16. Governance and status

This document defines a proposed architecture. It does not certify that any EIS service, provider, model, MCP server, or workflow currently conforms.

Implementation should proceed through separately versioned schemas, adapters, conformance fixtures, ledger/recovery tests, and capability assessments. Existing Conductor evidence gates and human authority remain in force.

**Institutional principle:** EIS owns the knowledge architecture, task contracts, evidence requirements, and commons. Specialist services contribute expertise and engineering artifacts. No individual model or provider owns the system, and no agent assertion becomes engineering truth without verification.

---

## References

- MCP specification: https://modelcontextprotocol.io/specification/
- MCP Tasks extension reference (2026-07-28): https://modelcontextprotocol.io/specification/2026-07-28/basic/utilities/tasks
- EIS Conductor repository: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor

## Change control

This draft is intended for review. Changes to task lifecycle, service capability declarations, artifact identity, evidence authority, or human governance require explicit review and versioned updates.