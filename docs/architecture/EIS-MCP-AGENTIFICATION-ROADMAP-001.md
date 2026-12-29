# EIS-MCP-AGENTIFICATION-ROADMAP-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — action plan; no production deployment or provider conformance implied  
**Planning horizon:** 2027

## 1. Purpose

Make 2027 the year EIS moves from isolated AI-tool experiments to a governed, asynchronous, interoperable MCP-agent engineering system.

EIS will not attempt to build every model or specialist agent. EIS will define the architecture, interfaces, task authority, evidence requirements, and acceptance boundaries that allow independently supplied specialists to contribute useful work and be replaced without losing provenance or control.

**Institutional principle:** Assign. Execute. Notify. Verify. Preserve.

## 2. Governing architecture

- **CONDUCTOR** owns task identity, authorization, dispatch, lifecycle, dependencies, durable ledger, idempotency, leases/fencing, recovery, artifact custody, evidence gates, and EIS verdict authority.
- **MCP client/host** connects to MCP servers, negotiates protocol capabilities, discovers tools/resources/prompts, invokes authorized capabilities, and receives results.
- **MCP server or adapter** exposes a defined capability surface. An adapter may connect a non-MCP model/provider or human/engineering service; it must not misrepresent the underlying contributor as MCP-native.
- **Specialist** performs a bounded assignment and returns identified outputs, provenance, execution status, and limitations.
- **Independent examiner and human governance** determine evidence status and acceptance. A producer cannot self-issue EIS acceptance.

MCP is an interoperability protocol, not EIS's task authority, durable ledger, trust model, or complete orchestration system.

## 3. Existing EIS foundations to reuse

This roadmap extends rather than duplicates existing work:

- research/architecture/EIS-ASYNC-PHOTONIC-MCP-FABRIC-001.md — asynchronous architecture and service classes.
- research/architecture/EIS-MCP-INTEROPERABILITY-TEST-001.md — protocol/fixture/EIS/Conductor test layering; existing G1 Inspector fixture, G2 client round-trip, and G3 synthetic contract validation evidence.
- schema/task/eis-specialist-service-execution.schema.json — specialist-service execution sidecar.
- schema/evidence/eis-artifact-manifest.schema.json — specialist artifact custody manifest.
- PR #163 — G4 synthetic Conductor ledger integration, subject to its own review and status.
- PR #161 — canonical EIS task/result contract lineage.

The above are branch/PR artifacts under review. Their existence does not imply merge, production deployment, live provider conformance, or human acceptance. Recheck each exact head and CI run before relying on it.

## 4. Action register

Status vocabulary: PLANNED, IN_PROGRESS, EVIDENCE_RECORDED, BLOCKED, NOT_TESTED, ACCEPTED. Only the authorized EIS review process may assign ACCEPTED.

| ID | Action | Deliverable / exit evidence | Initial status |
|---|---|---|---|
| AI-001 | Establish MCP architecture and vocabulary | This roadmap plus EIS-MCP-SPECIALIST-INTERFACE-001 | IN_PROGRESS |
| AI-002 | Define common specialist interface | Versioned interface contract aligned to canonical task/result and sidecar schemas | IN_PROGRESS |
| AI-003 | Evaluate document-reading specialist, beginning with FlexCompute candidate | EIS-MCP-DOCUMENT-READER-EVALUATION-001 with executed, attributable fixtures | PLANNED |
| AI-004 | Evaluate GitHub read-only reviewer | EIS-MCP-REVIEWER-CONFORMANCE-001 and evidence bundle | PLANNED |
| AI-005 | Build MCP learning path | EIS-MCP-LEARNING-PATH-001 with repeatable exercises | IN_PROGRESS |
| AI-006 | Compare providers and hosts | Provider interoperability matrix with demonstrated/available/unknown distinctions | PLANNED |
| AI-007 | Define Conductor/MCP task boundary | Existing task envelope + specialist sidecar + explicit lifecycle mapping | IN_PROGRESS |
| AI-008 | Test asynchronous lifecycle and recovery | Idempotency, disconnect, notification loss, retry, lease/fencing and recovery evidence | PLANNED |
| AI-009 | Establish specialist catalog | Versioned capability profiles and service directory | PLANNED |
| AI-010 | Connect Lowerer/Concretizer specialists | Candidate PIC workflow with separate physical evidence gates | PLANNED |
| AI-011 | Publish MCP maker learning pathway | Small reproducible client/server/agent projects | PLANNED |
| AI-012 | Open external specialist participation | Onboarding, conformance, licensing, security and evidence process | PLANNED |

## 5. Execution order and gates

### Stage 0 — Foundation
1. Complete AI-001 architecture and terminology.
2. Complete AI-002 interface contract.
3. Reconcile both against the canonical EIS task/result envelope and existing specialist sidecar. Do not create a competing task envelope.

**Exit:** interface vocabulary, ownership boundaries, schemas and status semantics reviewed together.

### Stage 1 — Two low-risk experiments
1. AI-003: document reader, using a small public, non-sensitive document fixture.
2. AI-004: GitHub reviewer, initially read-only and restricted to one repository and one pinned file.

**Exit:** executed evidence bundles. Provider documentation or configuration inspection alone is not execution evidence.

### Stage 2 — Learning and interoperability
1. AI-005: teach the protocol through small exercises.
2. AI-006: compare host, client, server, model, adapter and provider capabilities separately.

**Exit:** at least two independently implemented clients or service adapters complete the same bounded, harmless task contract, with differences recorded.

### Stage 3 — Conductor governance
1. AI-007: bind remote service identity to canonical EIS task and attempt identity.
2. AI-008: exercise failure, retry, duplicate, timeout, cancellation, lost-notification and recovery cases.

**Exit:** durable Conductor reconciliation and evidence custody; no reliance on exactly-once claims from a remote provider.

### Stage 4 — Engineering specialists
1. AI-009: publish capability profiles.
2. AI-010: connect engineering services incrementally, beginning with read-only inspection and synthetic candidate artifacts.

**Exit:** independent domain checks pass for the declared scope. No automatic design approval, fabrication, or tape-out authority.

### Stage 5 — Learning commons
1. AI-011: publish maker projects.
2. AI-012: onboard external contributors under the same task, security and evidence contracts.

**Exit:** an external specialist can be substituted without changing EIS task authority or losing source/artifact provenance.

## 6. Required capability distinctions

Every capability record must distinguish:
- DEMONSTRATED — executed in the identified session/environment with evidence.
- AVAILABLE_NOT_TESTED — advertised or documented, but not executed.
- NOT_AVAILABLE — explicitly unsupported in the identified environment.
- UNKNOWN — not established.

Apply these distinctions separately to model, application/host, MCP client, MCP server, adapter, provider account/plan, and execution environment.

## 7. Safety and authority boundaries

- Read-only is the default.
- Use least-privilege credentials and repository/path allowlists.
- Never place secrets in Git, prompts, transcripts, or public evidence.
- Treat documents, tool outputs and remote artifacts as untrusted data.
- Do not test write restrictions by attempting a real write against an EIS repository.
- No merge, approval, release, paid service, deployment, foundry, fabrication or tape-out action without separate explicit authorization.
- A successful tool call is not proof of correct engineering.
- A completed remote task is not EIS acceptance.
- An LLM's claim is not execution evidence.

## 8. Initial measurement set

Establish a baseline before setting numerical targets: specialist interface conformance; task completion and blocked rates; evidence completeness; independent verification rate; retry/recovery success; provider substitution effort; and accepted useful work per joule when energy boundaries are defined.

## 9. Immediate next actions

1. Review and align EIS-MCP-SPECIALIST-INTERFACE-001 with existing PR #161/#162/#163 contracts.
2. Run a document-reader evaluation only after an operator supplies an authorized FlexCompute endpoint/session or a substitute public fixture.
3. Execute the GitHub reviewer test only after its exact host configuration and credential scope are established.
4. Preserve each result, including failures and unavailable capabilities, as a versioned evidence artifact.

## 10. Non-claims

This roadmap does not claim that FlexCompute has been connected to EIS, that GitHub remote MCP read-only enforcement has been executed, that a production multi-agent system exists, or that the existing synthetic Conductor tests establish live-provider conformance.

**Theory once. Engineering many times. Evidence every time.**
