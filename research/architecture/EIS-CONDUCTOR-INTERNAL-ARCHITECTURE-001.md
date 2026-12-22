# EIS-CONDUCTOR-INTERNAL-ARCHITECTURE-001

**Status:** Design specification / proposed architecture  
**Version:** 0.1.0  
**Date:** 2026-12-19  
**Implementation status:** Not implemented or CI-qualified by this document  
**Authority:** Earth ICT, SPC human owner retains policy, approval, and merge authority

## 1. Purpose and scope

This specification decomposes the EIS Conductor into internal services, defines service ownership and trust boundaries, specifies interface and event contracts, and maps the target architecture to existing repository contracts and known implementation gaps.

The Conductor is the deterministic control plane for lifting application intent into formal design representations, lowering approved representations into specific embodiments, and qualifying evidence from analysis and physical realization. Specialist agents and tools are replaceable workers. They do not own acceptance policy, authorization, signing keys, or release decisions.

This document is a design specification. It does not implement services, alter PR #125, PR #130, Issue #117, or Track A / PR #115, and does not authorize merging, paid simulation, external service use, source acquisition, foundry access, fabrication, tapeout, measurement, or release.

### 1.1 Design principles

1. Workers are untrusted producers. Worker output is a claim plus artifact references, not an acceptance decision.
2. Conductor-owned verifiers establish evidence. Verification runs outside agent write/control boundaries against pinned inputs.
3. The verdict engine consumes recorded evidence only. It must not accept agent-reported booleans as proof.
4. Identity is content-bound. Downstream consumers resolve immutable content IDs and digests, not mutable paths.
5. Authorization is stage-specific. Authorization to analyze does not imply authorization to simulate, package, submit, fabricate, or measure.
6. Unknown is not pass. Missing evidence or unavailable verification yields INCONCLUSIVE and blocks progression.
7. HOTL decisions are durable evidence. Consequential approval must be recorded in the ledger with scope and identity.
8. Formal and physical truth remain distinct. Lean proves statements under formal assumptions; physical claims require appropriately qualified evidence.
9. Multi-fab, multi-designer and multi-embodiment are first-class. Design intent is separate from a fab-specific embodiment and its device population.
10. Six Sigma is a learning and capability objective, not a default status. Population claims require a qualified measurement system and representative evidence.

## 2. Logical architecture

    flowchart TB
      subgraph UNTRUSTED["Worker boundary — untrusted"]
        LIFT["Lifting / application workers"]
        LOWER["Schedule / layout / lowering workers"]
        ANALYZE["Static analysis / simulation workers"]
        INGEST["Measurement and fab-data adapters"]
      end
      subgraph TRUSTED["Conductor-controlled services"]
        API["Task / Result API"]
        REG["Contract + schema registry"]
        ORCH["Orchestrator / scheduler"]
        POLICY["Policy + authorization engine"]
        CUST["Custody verifier"]
        LEAN["Lean verification service"]
        SIMAUTH["Simulation authorization broker"]
        VERDICT["Deterministic verdict engine"]
        LEDGER["Append-only evidence ledger"]
        HOTL["HOTL approval gate"]
        EVENT["Event journal / replay"]
      end
      subgraph STORAGE["Controlled data plane"]
        ART["Content-addressed artifact store"]
        CACHE["Derived artifact cache"]
        TENANT["Protected tenant / foundry data"]
      end
      API --> REG --> POLICY --> ORCH
      ORCH --> LIFT
      ORCH --> LOWER
      ORCH --> ANALYZE
      ORCH --> INGEST
      LIFT --> ART
      LOWER --> ART
      ANALYZE --> ART
      INGEST --> ART
      ART --> CUST
      ART --> LEAN
      SIMAUTH --> ANALYZE
      CUST --> VERDICT
      LEAN --> VERDICT
      POLICY --> VERDICT
      REG --> VERDICT
      VERDICT --> LEDGER
      LEDGER --> HOTL
      HOTL --> LEDGER
      LEDGER --> ORCH
      ORCH --> EVENT
      LEDGER --> EVENT
      ART <--> CACHE
      ART <--> TENANT

The diagram is logical, not a deployment topology. A service may initially be a library or isolated CI job, provided its trust and interface contract is preserved. A worker must not gain authority merely because a component is deployed in the same CI runner.

## 3. Service ownership and interfaces

### 3.1 Common interface conventions

Every service request and response is versioned and carries:
- schema ID and schema version;
- task ID, attempt ID, and correlation ID where task-scoped;
- immutable artifact IDs and SHA-256 digests for inputs and outputs;
- issuer/service identity and implementation version;
- UTC event time plus a monotonic sequence or ledger position;
- explicit epistemic status and evidence class where claims are made.

Canonical serialization must be specified before signing or digesting. JSON canonicalization, Unicode normalization, numeric representation, and omitted-versus-null handling must be fixed by the relevant schema/version. A digest is over canonical bytes, not a pretty-printed rendering.

### 3.2 Service catalogue

| Service | Owner / trust class | Primary interface | Output | Fail-closed behavior |
|---|---|---|---|---|
| Contract & Schema Registry | Conductor platform / trusted configuration | resolve_contract(id, version); validate(schema, payload) | Pinned schema and validation result | Unknown or revoked version: REJECT |
| Task / Result API | Conductor platform / trusted ingress | submit_task(TaskEnvelope); submit_result(ResultEnvelope) | Accepted envelope ID or structured rejection | Malformed envelope: REJECT |
| Orchestrator / Scheduler | Conductor runtime / trusted | dispatch(task); heartbeat(lease); cancel(attempt); recover() | Lease-bound assignment and state transitions | Lease expiry invalidates attempt; stale result not accepted |
| Policy & Authorization Engine | Governance / trusted | authorize(action, scope, evidence); evaluate_constraints(task, evidence) | Authorization decision and reason codes | Missing authorization: INCONCLUSIVE; prohibited action: REJECT |
| Custody Verifier | Security / trusted verifier | verify_manifest(manifest, expected_roles) | Per-role custody receipts | Missing bytes/verifier: INCONCLUSIVE; malformed or mismatch: REJECT |
| Lean Verification Service | Formal verification / trusted, outside agent control | verify_lean(request) | Signed verifier report bound to task, attempt, nonce and digests | Unavailable: INCONCLUSIVE; invalid proof/statement/policy: REJECT |
| Simulation Authorization Broker | Governance + model registry / trusted authorization | authorize_simulation(request) | Authorization record and pinned run envelope | Unauthorized paid/external run: REJECT |
| Analysis / Simulation Worker | Engineering worker / untrusted | execute(run_envelope) | Output artifacts and run claims | Failure is not evidence promotion |
| Verdict Engine | Conductor platform / trusted pure evaluator | evaluate(contract, evidence_snapshot, policy_version) | Deterministic verdict record | Required evidence missing: INCONCLUSIVE |
| Evidence Ledger | Evidence governance / trusted record | append(event); get_snapshot(task); verify_chain(range) | Append-only hash-chained record | Write/chain failure: block progression |
| Artifact Store | Data plane / trusted storage | put(bytes, metadata); get(content_id); verify(content_id, digest) | Immutable content ID and verified bytes | Digest mismatch: REJECT; unavailable object: INCONCLUSIVE |
| Identity & Configuration Registry | Configuration governance / trusted | resolve_identity(tuple); pin_configuration(ref) | Immutable identity/configuration record | Ambiguous or changed identity: REJECT |
| HOTL Approval Gate | Human owner / human authority | record_decision(request, decision) | Ledger-bound approval/rejection | No valid approval: progression blocked |
| Event Journal / Replay | Conductor runtime / trusted record | append_event(event); replay(stream, cursor) | Ordered state reconstruction | Sequence/hash gap: stop replay and quarantine |

Trust clarification: the trusted set is not limited to two services. Trust is capability-based. Only Conductor-controlled components may issue authoritative leases, verify custody, sign verifier reports, authorize stages, evaluate verdicts, append authoritative ledger entries, and record approvals. Worker adapters remain untrusted even when operated by EIS.

### 3.3 Task envelope — interface sketch

    {
      "schema_id": "EIS-CONDUCTOR-TASK-ENVELOPE",
      "schema_version": "1.0.0",
      "task_id": "stable-task-id",
      "attempt_id": "conductor-issued-attempt-id",
      "contract_ref": {"id": "contract-id", "version": "pinned-version", "digest": "sha256"},
      "requested_stage": "SCHEDULE_BINDING",
      "input_artifacts": [
        {"role": "UPSTREAM_LIFT", "content_id": "cas:...", "sha256": "..."}
      ],
      "workload_ref": {"id": "workload-id", "version": "1.0.0", "digest": "sha256"},
      "design_intent_ref": null,
      "embodiment_ref": null,
      "policy_ref": {"id": "policy-id", "version": "pinned-version", "digest": "sha256"},
      "authorization_refs": [],
      "issued_nonce": "attempt-bound-random-nonce"
    }

This is illustrative, not an implemented schema. Null identity fields mean not yet bound; they must not be filled by a worker where policy forbids hardware or topology selection.

### 3.4 Result envelope — interface sketch

    {
      "schema_id": "EIS-CONDUCTOR-RESULT-ENVELOPE",
      "schema_version": "1.0.0",
      "task_id": "stable-task-id",
      "attempt_id": "conductor-issued-attempt-id",
      "worker_identity": "worker-id",
      "worker_version": "pinned-or-recorded-version",
      "input_digests": [],
      "output_artifacts": [
        {"role": "LOWERING_OUTPUT", "content_id": "cas:...", "sha256": "..."}
      ],
      "claim_refs": [],
      "completion_status": "COMPLETED",
      "issued_nonce": "same-attempt-nonce"
    }

A Result is a submission, not an acceptance. Worker claims are retained as untrusted claims and independently checked by relevant verifiers.

## 4. Trust boundaries and security invariants

### 4.1 Trust zones

| Zone | Contents | Allowed capabilities | Explicitly prohibited |
|---|---|---|---|
| Z0 Human authority | Human owner / authorized approver | Approve policy versions and scoped consequential transitions | Silent delegation of release authority to a worker |
| Z1 Conductor control | API, registry, orchestrator, policy, verdict, ledger | Issue tasks, authorize, evaluate, record | Treat agent claims as verified evidence |
| Z2 Trusted verifier | Custody verifier, clean Lean verifier, signature service | Read pinned artifacts; verify; sign reports | Worker write access to verifier keys or pinned signatures |
| Z3 Worker sandbox | Lifting, lowering, analysis and adapter workers | Read task-scoped inputs; write candidate outputs | Policy edits, ledger mutation, signing, approval, changing pinned inputs |
| Z4 Artifact/data plane | CAS, caches, protected tenant/fab data | Immutable storage and scoped retrieval | Mutable content under an existing content ID; cross-tenant disclosure |
| Z5 External systems | Foundry services, paid simulators, external repositories, instruments | Only explicitly authorized and scoped integration | Implied access, purchase, submission, fabrication or measurement |

### 4.2 Mandatory invariants

1. Verdict isolation: Verdict Engine reads only the pinned contract/policy and ledger-recorded verifier outputs, custody receipts, and HOTL records. It never reads raw worker booleans as authoritative evidence.
2. Verifier isolation: Lean verification runs in a clean environment outside agent control. Signing keys are held by a restricted service identity or HSM-backed key service, never exposed to workers.
3. Attempt binding: Every task attempt receives a Conductor-issued nonce. Reports bind task ID, attempt ID, nonce, contract digest, verifier version and exact input digests. Stale or cross-task reports are rejected.
4. Content identity: Downstream consumers retrieve by immutable content ID and verify digest. A path is a locator, not identity.
5. Custody before use: Required input roles have verified receipts before the corresponding stage consumes them.
6. Append-only decisions: Verdicts, approvals, key rotations, policy changes and invalidations are ledger events; corrections append superseding events rather than rewriting history.
7. No authorization inheritance: A stage's authorization does not automatically authorize a later or more consequential stage.
8. Tenant isolation: Foundry and designer proprietary inputs are scoped by tenant, contract and purpose. Cross-tenant aggregation requires explicit data rights and policy.
9. Fail closed: Missing required verifier, signature, custody, authorization, identity or evidence means no ACCEPT and no progression.
10. Replay safety: Replayed events are idempotent by event ID and sequence; duplicate result submissions cannot cause duplicate state transitions.

### 4.3 Signed verifier report

The Lean verifier report must bind:
- report schema/version, verifier ID and pinned verifier commit;
- toolchain identity (Lean, Lake, Mathlib/dependencies, auditor);
- task ID, attempt ID and issued nonce;
- contract ID/version/digest and pinned obligation-signature module digest;
- exact input artifact content IDs and SHA-256 digests;
- one result per required obligation, including statement-match result, proof state, axiom set and sorryAx/forbidden-axiom audit;
- build and audit exit status;
- policy evidence references and their digests;
- issue time, canonical report digest, signing algorithm, key ID and signature.

Verification sequence:
1. Validate report schema against pinned version.
2. Verify key is pinned, active and permitted for the contract.
3. Verify signature over canonical report bytes.
4. Verify task, attempt, nonce, contract and artifact bindings.
5. Verify verifier version and toolchain against allowlists.
6. Require exactly one report entry per required obligation.
7. Verify statement match against pinned obligation signatures, not theorem names.
8. Enforce proof-state and axiom policy, including rejection of sorryAx and other explicitly prohibited dependencies.
9. Verify every required policy constraint has matching independently generated policy evidence.
10. Append verification result and report digest to ledger.

Acceptance modes: A separately controlled, hermetic, pinned verifier may issue a signed report that the Conductor verifies (Mode A). For fabrication-bound, qualification-bound, or same-principal worker/producer cases, the contract should require Conductor re-execution (Mode B). The contract registry chooses the mode; a worker cannot downgrade it.

### 4.4 Statement matching

Axiom audit alone is insufficient: a theorem can have an acceptable axiom set while proving the wrong proposition. Each formal contract must pin a read-only Lean obligation-signature module. The verifier resolves each required declaration and checks definitional equality (isDefEq) between the pinned statement type and the submitted theorem type in a clean verification environment.

- A matching theorem name without matching type is REJECT.
- A missing theorem is INCONCLUSIVE.
- A type mismatch is REJECT.
- A changed signature-module digest is REJECT.
- sorryAx, unapproved axioms, or prohibited unsafe/opaque proof paths are REJECT under the applicable contract policy.
- The signature module is a versioned, human-approved contract artifact.

The exact Lean meta implementation and policy for options, macros, unsafe declarations and native reduction require implementation review and tests; this document does not claim the illustrative check is already implemented.

## 5. Event model

Events are immutable facts about attempted state transitions, not mutable status fields. Each event carries event ID/type/version, task and attempt IDs, sequence, UTC timestamp, producer service, immutable payload reference and digest, previous event digest, and current event digest.

The payload is canonicalized and stored as an immutable artifact when nontrivial. Event ordering is by ledger sequence, not wall-clock time alone.

### 5.1 Event catalogue

| Event | Producer | Required payload / meaning |
|---|---|---|
| CONTRACT_RESOLVED | Registry | Contract/version/schema digests and policy version |
| TASK_SUBMITTED | Task API | Task envelope digest and submitter identity |
| TASK_VALIDATED | Registry/API | Schema result and validation report reference |
| POLICY_EVALUATED | Policy engine | Constraints, evidence refs, result and reason codes |
| AUTHORIZATION_GRANTED / AUTHORIZATION_DENIED | Policy engine / HOTL | Action, scope, principal, conditions, expiry |
| TASK_LEASED | Orchestrator | Worker identity, lease ID, attempt, expiry and nonce |
| LEASE_HEARTBEAT | Orchestrator | Lease ID and heartbeat sequence |
| LEASE_EXPIRED / TASK_CANCELLED | Orchestrator | Invalidated attempt and reason |
| ARTIFACT_STAGED | Artifact store | Content ID, digest, size, role and producer |
| CUSTODY_VERIFIED / CUSTODY_FAILED | Custody verifier | Per-role receipt and verifier identity |
| WORKER_RESULT_RECEIVED | Task API | Result digest and worker identity; not an acceptance |
| LEAN_VERIFICATION_STARTED / LEAN_VERIFICATION_COMPLETED | Lean service | Attempt, pinned toolchain, report digest and outcome |
| STATEMENT_MATCH_COMPLETED | Lean service | Obligation IDs, matched status and signature digest |
| SIMULATION_AUTHORIZED / SIMULATION_DENIED | Simulation broker | Model/solver, cost class, authorization and scope |
| ANALYSIS_COMPLETED | Worker / adapter | Run identity and output artifact references |
| VERDICT_RECORDED | Verdict engine | Verdict, reason codes, policy and evidence snapshot digest |
| HOTL_APPROVAL_RECORDED / HOTL_REJECTION_RECORDED | HOTL gate | Approver, scope, decision, expiry and evidence snapshot |
| STAGE_ADVANCED / STAGE_BLOCKED | Orchestrator | From/to stage and qualifying decision |
| POLICY_VERSION_PINNED | Registry / HOTL | Policy digest and effective scope |
| SIGNING_KEY_ROTATED / SIGNING_KEY_REVOKED | Key service | Key IDs, effective window and approval |
| MEASUREMENT_INGESTED | Measurement adapter | Raw-data digests, instrument, calibration and domain |
| QUALIFICATION_DECIDED | Qualification service | Contract, operating domain, population scope and decision |
| EVENT_REPLAY_COMPLETED / EVENT_REPLAY_HALTED | Replay service | Cursor, chain digest and any detected gap |

### 5.2 State transition rules

- A task is dispatched only after schema validation and policy authorization.
- A worker result cannot complete an attempt until output artifacts are staged and required custody checks pass.
- Lease expiry invalidates that attempt. Late results are retained for audit but cannot be accepted under the expired attempt.
- A new attempt receives a new nonce and attempt ID.
- A stage advances only after the verdict engine returns an eligible verdict and every required HOTL approval is present and scope-matched.
- INCONCLUSIVE blocks progression; it is not silently retried as ACCEPT. Retry is a new explicit attempt with a recorded reason.
- REJECT blocks the prohibited path. A corrected task requires a new version or attempt as defined by the contract.
- PARTIAL is permitted only where the contract allows it, and remains quarantined.
- Event replay must reconstruct the same state and verdict from the same ordered event stream and pinned policy/contract versions.

## 6. Verdict and quarantine semantics

The verdict engine is a deterministic function of: contract digest, schema result, verified evidence snapshot, policy digest, verifier reports, authorization records, and HOTL records.

| Verdict | Meaning | Progression |
|---|---|---|
| ACCEPT | All required evidence and checks pass for this exact scope | Only to explicitly authorized next stage |
| REJECT | Prohibited action, malformed identity, integrity failure or known failed mandatory condition | Block |
| INCONCLUSIVE | Required evidence/check/authorization absent, unavailable or not evaluated | Block; gather evidence or issue a new attempt |
| PARTIAL | Contract explicitly permits partial result | Quarantine; no downstream use unless separately authorized |

Quarantine is mandatory for missing/unverified required custody, identity or digest mismatch, missing authorization, unresolved mandatory obligations, failed or unevaluated required equivalence, out-of-domain evidence, or incomplete stage output. A quarantined artifact cannot be consumed by a later stage as if accepted.

The exact ACCEPT/REJECT/INCONCLUSIVE/PARTIAL matrix remains contract-specific. The verdict engine must not invent a global rule that overrides a more restrictive contract.

## 7. Lifting and lowering stage interfaces

| Stage | Input | Worker output | Required Conductor checks | Authorization boundary |
|---|---|---|---|---|
| Application abstraction | Service/problem statement | Architecture-neutral workload spec | Identity, provenance, completeness and unresolved assumptions | No hardware choice |
| Formal lifting | Workload spec | Lean contracts, obligation trace, formal representation | Pinned build, statement match, axiom audit, source digest | Formal task scope |
| Canonical design intent | Accepted abstract/formal refs | Typed operator/dataflow/resource representation | Contract consistency, obligation disposition, digest lineage | No embodiment selection unless scoped |
| Schedule binding | Design intent + resource envelope | Schedule, buffer/credit and token-flow artifacts | Token conservation/uniqueness, schedule binding, config epoch, resource bounds | G1 execution authorization |
| Layout generation | Accepted schedule + approved embodiment | Fab-specific layout/netlist and reports | Embodiment identity, PDK revision, DRC/LVS, custody, policy | G1 + embodiment binding |
| Simulation / analysis | Authorized model, exact embodiment and inputs | Trace/model output and analysis report | Solver/model identity, run inputs, evidence class, uncertainty and policy | Existing/no-cost analysis unless paid simulation separately approved |
| Fab package preparation | Accepted artifacts and approved dossier scope | Versioned fab package and manifest | Complete provenance, fab/process/PDK binding, package audit | Package preparation approval; not submission or fabrication |
| Physical realization | Separately approved fab package | Device and run identities | Human-controlled external process and custody | Separate explicit fabrication authorization |
| Measurement / qualification | Device + qualified measurement protocol | Raw measurements and derived metrics | Calibration, reference planes, conditions, uncertainty, population scope | Separate measurement/qualification authorization |

The stage list is a target lifecycle, not a claim that any stage is presently implemented or authorized. FAB_PACKAGE permission only permits preparation of the specifically scoped package; it does not authorize external submission, tapeout or fabrication.

## 8. Mapping to existing EIS repository work

| Existing item | Relevant contribution | Conductor service / interface | Current limitation or gap |
|---|---|---|---|
| PR #125 — custody verifier | Local manifest/byte/hash/size verifier; rejects traversal, symlinks, duplicate IDs and malformed inputs | Custody Verifier | Synthetic fixtures do not establish real asset custody or rights clearance |
| PR #130 — Task input custody adapter | Binds task input roles to custody verification | Task API + Custody Verifier | Structured receipts and immutable staged handoff remain relevant follow-ups |
| Issue #132 — immutable staged-input handoff / TOCTOU | Prevents bytes changing between verification and use | Artifact Store + Custody Verifier | Content-addressed storage and consumer-by-content-ID semantics need implementation |
| Issue #117 — dataflow semantics/compiler lowering | Compiler/dataflow semantics and lowering work | Lowering Worker + contract registry | Not lease recovery; do not conflate with orchestration recovery |
| PR #115 — Track A repair | Separate historical Lean repair | Lean service integration only where explicitly referenced | This architecture does not modify or supersede Track A |
| PR #145 — memory/data movement model | Logical tensor versions, allocations, movement events and liveness | Canonical design intent + lowering interfaces | Contract/schema validation and integration still required |
| PR #146 — video problem / independent KKA exploration | Architecture-neutral workload and formal exploration | Lifting + formal verification | Lean build failure must be diagnosed before formal artifacts are accepted |
| PR #147 — Lean obligation tracing | Source-independent obligation trace schema and diagnostics | Lean service + evidence ledger | Signed verifier report and pinned statement matching are not yet implemented |
| PR #148 — KKA lowering contract v0.2.0 | Stage authorization, custody receipts, equivalence states, evidence and quarantine semantics | Task/Result API + policy + verdict | JSON Schema validation, fixtures and semantic gate implementation remain outstanding |
| PR #139–142 — fab, PDK and performance qualification contracts | Multi-fab lifecycle, common component test intent, bins and workload-to-market requirements | Identity registry + qualification service | Measurement-system qualification, numeric limits and population evidence remain future work |

### 8.1 Integration distinctions

- PR #125 and PR #130 provide verifier/adapter foundations, not a complete production Conductor trust boundary.
- Issue #132 is the direct pointer for immutable staging and TOCTOU closure.
- PR #147 obligation IDs and PR #148 lowering obligations should join through exact contract and artifact digests, not name-only references.
- PR #146's workload-neutral video direction remains independent of VRT/REDS4 source access. This architecture introduces no VRT or REDS4 dependency.
- PR #115 and Issue #117 retain their distinct scopes. This document does not relabel either item.
- A signed report format is a proposed interface; no signing key, HSM, CI service account or production verifier is asserted to exist.

## 9. Implementation sequence and acceptance criteria

Implementation proceeds in dependency order. Do not start with a distributed service deployment.

### M0 — Contract and interface freeze
- Define canonical Task, Result, Event, ArtifactRef, CustodyReceipt, VerifierReport, Verdict and HOTLDecision schemas.
- Pin schema digests and canonical serialization rules.
- Define reason-code registry and verdict truth table.
- Acceptance: schema positive/negative fixtures pass; unknown versions fail closed.

### M1 — Immutable artifact and custody boundary
- Define content-addressed artifact IDs and immutable read API.
- Integrate PR #125 verifier with PR #130 task-role adapter.
- Close Issue #132 TOCTOU gap by staging bytes once and consuming the verified content ID.
- Acceptance: substitution, mutation, path traversal, symlink, duplicate role, missing bytes and digest mismatch tests behave deterministically.

### M2 — Evidence ledger and event replay
- Implement append-only hash-chained event records and idempotency keys.
- Implement deterministic replay and recovery from lease/result/verdict events.
- Acceptance: replay of a captured event stream reconstructs identical task state and verdict; tampering or sequence gaps halt replay.

### M3 — Trusted Lean verifier
- Run pinned Lean toolchain in a clean service boundary.
- Add pinned obligation-signature modules and isDefEq statement matching.
- Emit signed reports bound to task, attempt, nonce and artifact digests.
- Acceptance: forged signature, stale nonce, changed statement, trivial theorem under expected name, missing obligation, sorryAx, forbidden axiom and unavailable verifier tests fail closed as specified.

### M4 — Policy and deterministic verdict engine
- Implement contract-specific stage matrix, authorization checks, quarantine and evidence-class rules.
- Keep evidence class separate from epistemic tag.
- Acceptance: complete positive/negative fixtures for each stage and gate; no worker claim can directly produce ACCEPT.

### M5 — Orchestrator reliability
- Implement leases, heartbeat, cancellation, crash recovery, stale-result rejection and idempotent retries.
- Acceptance: failure-injection tests demonstrate no double-dispatch acceptance, no stale result acceptance and deterministic recovery.

### M6 — HOTL approval integration
- Record approver, decision, scope, policy/contract digest, evidence snapshot digest and expiry.
- Acceptance: approval for one stage, embodiment, version or task cannot authorize another.

### M7 — Fab and qualification adapters
- Integrate PDK/embodiment identity, measurement ingestion and qualification profiles only after preceding controls are accepted.
- Acceptance: domain, calibration, uncertainty and population scope are mandatory for claims that require them; simulation is never promoted to measurement.

No milestone above authorizes paid external simulation, external source access, foundry engagement, fabrication, tapeout, or measurement. Each requires a separately recorded approval.

## 10. Non-goals and unresolved design decisions

This document does not implement the Conductor or claim current services are deployed, secure, signed or production-ready. It does not select a photonic topology, fab, PDK or physical embodiment; require VRT, REDS4 or a particular restoration network; claim physical performance, energy savings, yield or Six Sigma capability; or authorize paid compute, external services, foundry access, fabrication, tapeout, measurement or release.

Decisions requiring explicit design review:
1. Canonical JSON format and digest/signature profile.
2. Event-store technology, hash-chain anchoring and retention policy.
3. Key custody, HSM availability, rotation and revocation operations.
4. Verifier sandboxing, toolchain allowlists and dependency mirroring.
5. Tenant isolation and data-rights enforcement model.
6. Whether event and artifact stores are separate services or one service with distinct APIs.
7. Exact contract-specific stage matrices and reason-code taxonomy.
8. Operational SLOs for lease expiry, verifier availability and recovery.

## 11. Governing invariants

> No design transition without an identified input, an authorized operation, a traceable output and an explicit acceptance decision.
>
> No physical-performance claim without evidence appropriate to that claim.
>
> No consequential release without the required ledger-recorded human authorization.

The Conductor's verdict is necessary evidence for human approval; it is never a substitute for human authority.
