# MCP Engineering Evidence & Independent Examination Pattern

**Identifier:** EIS-MCP-ENGINEERING-EVIDENCE-PATTERN-001  
**Status:** Community discussion draft  
**Origin:** Earth ICT, SPC (EIS)  
**Contribution type:** Informational engineering practice  
**Protocol changes:** None proposed  
**Version:** 0.1.0

## Abstract

The Model Context Protocol (MCP) provides a common interface through which AI applications connect to tools, resources and other capabilities. Successful MCP connectivity does not establish that an agent is competent, that its output is correct, or that its actions are trustworthy.

This document proposes a reusable engineering pattern for assigning work to MCP-connected agents, preserving attributable artifacts, independently reproducing results, examining evidence and governing authority. It is intended for software, scientific computing, formal verification, CAD, photonics, semiconductor design, robotics and laboratory automation.

The pattern uses existing MCP capabilities and ordinary engineering infrastructure. It does not require a change to the MCP protocol.

## 1. Problem statement

An MCP-connected agent may discover and invoke a tool, read engineering documents, generate code or a design, execute a simulation, and return a report. Those actions do not by themselves establish engineering correctness.

- Tool access is not demonstrated capability.
- A generated artifact is not independently verified evidence.
- Successful execution is not necessarily reproducible.
- Agreement by another LLM is not necessarily independent examination.
- An agent's confidence is not an acceptance decision.
- A cryptographic hash establishes byte identity, not scientific or engineering correctness.

## 2. Lifecycle pattern

`ASSIGN → EXECUTE → PRESERVE → REPRODUCE → EXAMINE → ACCEPT`

1. **Assignment:** define task identity, objective, constraints, permitted tools, expected outputs and acceptance criteria.
2. **Execution:** the submitting agent performs the work and records methods, dependencies, environment and limitations.
3. **Preservation:** retain the original submission, source references, versions, artifact hashes and execution records.
4. **Reproduction:** an independent worker attempts to reproduce specified results from preserved inputs and instructions.
5. **Examination:** an examiner assesses the artifact, assumptions, methods, evidence, reproduction results and unresolved issues.
6. **Acceptance:** an authorized human or governing system makes an explicit decision against stated criteria.

These responsibilities may be implemented by separate agents, deterministic workers, services and people. They should not silently collapse into one self-approving agent.

## 3. Minimum record set

This package provides one JSON Schema and three example record types:

- **AssignmentRecord:** defines the task and authority boundary.
- **SubmissionRecord:** identifies the submitter, artifacts, source provenance, execution environment and claims.
- **ExaminationRecord:** records reproduction, independent examination, limitations and a proposed disposition.

Records should be immutable once issued. Corrections should create a new record that references the superseded record rather than silently rewriting history.

Preserve unique record and assignment identifiers; submitting or examining identity; repository, immutable revision and source paths; artifact names, media types, byte counts and SHA-256 digests; toolchain and dependency versions; reproduction methods; claims and evidence classifications; limitations and unresolved questions.

## 4. Evidence classifications

| Classification | Meaning |
|---|---|
| `SOURCE_REPORTED` | A source or submitting party reports the claim |
| `ASSUMED` | The claim depends on an explicit assumption |
| `DERIVED` | The claim follows from identified inputs and a stated derivation |
| `SIMULATED` | The claim is supported by a computational model or simulation |
| `MEASURED` | A measurement record exists for the identified artifact and conditions |
| `PROVED_KERNEL` | A formal proof was checked by the stated proof kernel |
| `UNKNOWN` | Available evidence does not establish the claim |

These labels describe evidence status; they do not automatically establish quality. A formal result is conditional on its definitions, assumptions and proof environment. A simulation is not a measurement. A design target is not a result.

## 5. Independent reproduction and examination

An independent reproduction worker should receive the preserved assignment, inputs and submission artifacts, then attempt the specified reproduction without relying solely on the submitting agent's narrative.

An examiner should ask:
- Can the original assignment and submission be retrieved?
- Are the artifacts complete and their hashes consistent?
- Can exact source revisions and dependencies be identified?
- Can the stated result be reproduced?
- Are assumptions, boundary conditions and input semantics explicit?
- Do the claims match the artifacts and execution records?
- What remains unknown, untested or irreproducible?
- Is the examiner sufficiently independent of the submission?

A different LLM model is not, by itself, sufficient evidence of independence. Independence is better supported by separate identities, access boundaries, execution provenance, methods and review records.

## 6. Authority boundaries

**Submitting agent:** may read authorized sources, execute assigned work, invoke specifically permitted tools, generate candidate artifacts and report results.

**Reproduction worker:** may inspect preserved inputs and artifacts and attempt independent reproduction within its assigned scope.

**Examiner:** may inspect original artifacts, challenge claims, reproduce or request reproduction, and issue an examination record.

**Acceptance authority:** may accept, reject or return work for further examination and authorize advancement or additional permissions.

A submitting agent must not grant itself additional authority, approve its own work, or convert an unverified assertion into an accepted result.

## 7. Dispositions

An examination may recommend:
- `ACCEPT`: the defined evidence requirements are satisfied for the stated scope;
- `REJECT`: evidence contradicts one or more required criteria;
- `INCONCLUSIVE`: evidence is insufficient to decide.

The examination recommendation is not automatically the final engineering acceptance. The authorized acceptance authority and its decision must be recorded separately.

## 8. Relationship to MCP

The pattern is compatible with existing MCP architecture. MCP resources may expose authorized assignments and reference material; MCP tools may perform bounded work and retrieve evidence; hosts and clients may enforce authorization and manage lifecycle; repositories may preserve source and artifacts; CI, formal verification, simulation and EDA systems may produce domain-specific evidence.

The pattern does not prescribe one agent framework, transport, hosting provider, database, programming language or engineering tool. It does not require every MCP server to become an evidence-management server.

## 9. Reference implementation and conformance

The accompanying examples are illustrative synthetic records, not evidence of a production implementation. A conforming implementation should test:

1. Valid assignment, submission and examination records are accepted by the schema.
2. Missing identity, task linkage, artifact digest or disposition is rejected.
3. An artifact digest mismatch is detected by recomputing SHA-256 over actual bytes.
4. A submitting agent cannot write an examiner or acceptance decision into its own submission.
5. An examiner recommendation remains distinct from the authorized acceptance decision.
6. An incomplete reproduction produces an explicit limitation or an `INCONCLUSIVE` recommendation, not an automatic pass.

Schema validation alone does not establish artifact integrity, worker independence, authorization enforcement or engineering correctness. Those require runtime and process tests.

## 10. Non-goals

This proposal does not change MCP core protocol behavior, define a universal engineering correctness standard, claim that an LLM can prove physical correctness, require all MCP servers to implement evidence custody, require a single orchestration framework, replace human engineering judgment, or treat hashes and successful tool calls as proof of scientific correctness.

## 11. Community questions

1. Is this useful as a cross-domain practice for MCP-connected engineering agents?
2. Which parts should remain implementation guidance rather than protocol requirements?
3. Would a shared evidence-record schema improve interoperability?
4. What existing community work should this build upon rather than duplicate?
5. What additional adversarial tests would make the pattern more useful?

## Proposed principle

**A connection establishes access. A test establishes capability. Reproduction establishes repeatability. Independent examination establishes evidential confidence. Authorized acceptance establishes engineering approval.**

---

**Earth ICT, SPC (EIS)**  
Community discussion draft; not an MCP-approved standard.
