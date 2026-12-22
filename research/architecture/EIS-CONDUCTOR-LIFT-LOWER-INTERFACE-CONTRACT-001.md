# EIS-CONDUCTOR-LIFT-LOWER-INTERFACE-CONTRACT-001

**Status:** Architecture contract proposal — REVIEW DRAFT / NOT ACCEPTED  
**Version:** 0.1.0  
**Date:** 2026-12-22  
**Parent:** EIS-CONDUCTOR-INTERNAL-ARCHITECTURE-001 / PR #149  
**Authority:** Earth ICT, SPC human owner retains policy, approval, and merge authority  
**Implementation:** No runtime service or production gate is implemented by this document

## 1. Purpose

Define the interface where EIS Conductor joins formal lifting and engineering lowering. The contract is deliberately symmetric about evidence and asymmetric about what each side may claim:

- **Lifting tells us how it is specified to work:** derive the application and system description, define semantics and assumptions, construct mathematical/architectural abstractions, and produce explicit proof obligations.
- **Lowering constructs a named realization and tests whether it works:** map an approved abstraction into a named embodiment, realize components and interfaces, produce implementation artifacts, and obtain the applicable independent structural, physical-model, and—only when separately authorized—measurement evidence.

The Conductor is the controlled boundary governor, not a third source of truth or a fourth technical pillar. It preserves identity, meaning, constraints, obligations, provenance and evidence as artifacts cross the theory/practice boundary. It does not itself prove the handoff correct, turn a formal proof into physical evidence, or turn a successful tool run into proof of the original abstraction. It records the results of independent checks and derives machine verdicts from admissible evidence under pinned contracts and policy.

This document specifies a proposed contract and review tasks. It does not authorize implementation, hardware/topology selection, simulation, paid compute, PDK execution, foundry access, layout generation, fabrication, measurement, tapeout, release or merge.

## 2. Foundational rule

**Lifting specifies what must be true. Lowering constructs and checks a named realization. Conductor preserves the contract and records independently verified evidence across that boundary.**

A complete design-flow record must preserve three distinct propositions:

1. **Intent validity:** the upstream model and formal statements are well-formed and satisfy the proved properties under declared assumptions.
2. **Realization validity:** a particular downstream embodiment satisfies mapped constraints and its own independent checks.
3. **Refinement correspondence:** the downstream realization is connected to upstream intent by explicit, checked correspondence obligations.

None implies the other two. A Lean theorem about an abstract graph does not establish DRC, optical behavior, process compatibility, yield or performance. DRC/LVS or a successful simulator run does not establish that the implementation preserves all upstream semantics. A lowering worker's preservation claim is not evidence until independent checks establish the correspondence.

## 3. Flow model

1. **Application intent:** workload, environment, quality/service objective, constraints, boundary and acceptance metrics.
2. **Formal lift:** semantic model, assumptions, definitions, theorem/obligation set, proof evidence and unresolved questions.
3. **Architecture abstraction:** architecture-neutral operator/dataflow/field model and candidate algorithm families; alternatives remain alternatives until explicitly selected.
4. **Embodiment contract:** approved technology/process/PDK identity, component capabilities, ports, operating domain, calibration and physical constraints.
5. **Lowering plan:** explicit mappings from abstract entities and operations to physical components, ports, routes, control and interfaces.
6. **Concrete artifacts:** netlist, layout, parameter/configuration records, model references and build provenance.
7. **Independent qualification:** structural checks, DRC/LVS, compact-model and simulation checks, measurement-system checks and physical measurements as separately authorized.
8. **Refinement closeout:** evidence-backed comparison against upstream obligations and acceptance metrics.

This sequence is not a blanket authorization ladder. Every stage has its own policy and authorization gate. A later stage cannot inherit authority merely because an earlier stage passed.

## 4. Typed handoff objects

These are conceptual contract objects. Exact schemas, canonicalization and signatures require separate freeze and test work.

### 4.1 LiftPackage

Produced by lifting workers and accepted only after independent verification.

Required content:
- application specification ID and digest;
- semantic model ID and digest, including input/output domains and observable semantics;
- assumption set with stable IDs, precise statements, scope, provenance and evidence class;
- obligation manifest with stable obligation IDs, theorem statements or machine-readable predicates, origin, dependencies and status;
- formal artifacts with exact source/toolchain/dependency identity, proof/build logs and verifier report references;
- candidate abstractions and algorithm alternatives with status; no implicit winner;
- explicit nonclaims;
- digest over canonical package contents.

Obligation statuses must distinguish PROVED_KERNEL, PROVED_BY_CHECKED_TOOL, ASSUMED, SOURCE_REPORTED, MEASURED, UNKNOWN, BLOCKED and FAILED. These are not interchangeable. ASSUMED cannot be promoted to PROVED_KERNEL by worker prose.

### 4.2 EmbodimentContract

A separately approved description of a target embodiment. It is not selected by a lowering worker.

Required content:
- process/foundry/PDK identity and exact revision where applicable;
- component catalogue and source/model provenance;
- port, direction, mode, wavelength/frequency and connectivity semantics;
- operating domain and parameter ranges;
- physical, thermal, electrical, optical, packaging and interface constraints;
- allowed component substitutions and equivalence criteria;
- required verification methods and evidence classes;
- exclusions and unresolved process/model coverage.

The embodiment contract may be absent during architecture-neutral exploration. No concrete physical lowering may proceed without a separately approved immutable embodiment identity.

### 4.3 LoweringPackage

Produced by lowering workers against an accepted LiftPackage and approved EmbodimentContract.

Required content:
- exact upstream lift-manifest digest;
- exact embodiment contract ID/version/digest;
- mapping manifest from each abstract entity/operation/port/constraint to concrete entity/primitive/port/route/parameter;
- mapping disposition: EXACT, REFINEMENT, APPROXIMATION_WITH_BOUND, UNMAPPED or NOT_APPLICABLE;
- transformation provenance and tool versions;
- concrete artifact references and content digests;
- per-obligation preservation records, including proof/check method and evidence reference;
- newly introduced assumptions and constraints;
- unmapped obligations and residual risks;
- requested and completed stage;
- explicit nonclaims.

A LoweringPackage is a candidate result, not an accepted realization.

### 4.4 RefinementEvidencePackage

Produced by independent Conductor-controlled verifiers, not by the lowering worker.

For each upstream obligation and downstream check, record:
- stable obligation/check ID and source contract digest;
- upstream statement/constraint identity;
- concrete artifact digest(s);
- verification method and pinned toolchain/configuration;
- raw evidence artifact and custody receipt;
- outcome PASS, FAIL, NOT_EVALUATED or INCONCLUSIVE;
- reason code and verifier identity;
- scope and validity domain;
- relationship to any approximation/error budget.

A refinement claim is acceptable only when required independent checks pass and evidence is complete. Unknown or missing evidence is not pass.

## 5. Semantic preservation and error accounting

Every transformation declares one of the following:

- **Exact preservation:** semantics are identical under the declared correspondence.
- **Refinement:** concrete behavior is a permitted implementation of abstract behavior, with a stated refinement relation.
- **Approximation:** deviation is bounded by an explicit metric, domain, assumptions and composed error budget.
- **Unmapped:** no correspondence is claimed.
- **Not applicable:** obligation is outside the stage's declared scope, with rationale.

Do not use a generic equivalent=true flag. Identify what is compared, input/output domains, metric and tolerance, operating point and calibration epoch, whether the bound is proved/assumed/simulated/measured, and uncertainty/population coverage where relevant.

For approximate mappings, component-level bounds must compose into a system-level bound under explicit dependence and accumulation assumptions. If a term is unknown, the system bound remains unresolved; it must not be filled with zero.

## 6. Conductor interface responsibilities

Conductor is responsible for:
1. pinning contract, policy, toolchain, artifact and embodiment identities;
2. validating schema and semantic cross-field invariants;
3. assigning task/attempt/nonce and enforcing lease and stage scope;
4. preserving content-addressed artifact custody;
5. dispatching replaceable specialist workers without transferring authority;
6. invoking independent formal, structural, physical and evidence verifiers;
7. recording machine verdicts from ledger-backed evidence, never worker claims;
8. keeping machine verdict separate from HOTL approval;
9. blocking progress on REJECT, INCONCLUSIVE, missing evidence, expired approval or unresolved required obligations;
10. maintaining replayable provenance from application intent through physical evidence.

Conductor must not invent missing assumptions or physical parameters; silently select an algorithm, topology, foundry, process or component; reinterpret UNKNOWN as a default; let a worker amend upstream contract during lowering; let downstream tool output rewrite upstream intent; treat simulation as measurement; treat formal proof as physical qualification; or let an agent approve its own work or control verifier keys.

## 7. Stage gate model

| Gate | Required evidence | What it can establish | What it cannot establish |
|---|---|---|---|
| L0 Application contract | workload spec, observable semantics, acceptance metrics, scope | problem sufficiently specified for formalization | algorithm/device correctness |
| L1 Formal lift | pinned Lean source/toolchain, kernel-checked obligations, assumption inventory | stated abstract properties under declared assumptions | physical realizability |
| L2 Architecture abstraction | semantic/dataflow consistency, alternative inventory, explicit unknowns | candidate representations are coherent | one candidate is optimal |
| E0 Embodiment authorization | human-approved process/PDK/component contract and scope | named embodiment may be used for scoped lowering | layout or performance correctness |
| D0 Lowering correspondence | complete mapping manifest and independently checked preservation obligations | mapped intent corresponds within declared scope | physical rule compliance or optical performance |
| D1 Structural realization | netlist/port/connectivity checks, DRC/LVS where authorized | structural checks passed for exact artifacts | optical performance, yield or measured behavior |
| P0 Physical-model evaluation | pinned model/configuration and authorized simulation evidence | simulated behavior in model domain | measured silicon behavior |
| M0 Measurement qualification | instrument/calibration/uncertainty/provenance and measured artifacts | measured behavior for declared samples/domain | universal population/yield claim without sampling evidence |
| R0 Refinement closeout | complete trace from upstream obligations to downstream evidence | end-to-end claims supported within accepted scope | claims outside that scope |

Gate names are local to this proposal and must be reconciled with existing EIS G1/G2/G3/G4 and lowering stage names before schema freeze. No existing gate number is silently redefined here.

Machine verdicts remain exactly ACCEPT, REJECT or INCONCLUSIVE. These verdicts are orthogonal to workflow lifecycle states such as DRAFT, LIFTED, EMBODIMENT_APPROVED, LOWERED, REFINEMENT_VERIFIED and ACCEPTED. A package's self-reported stage does not advance the workflow. A stage transition requires the applicable machine verdict over the pinned evidence snapshot and, where consequential or scope-changing, a separately authenticated, scoped, unexpired HOTL approval. HOTL authorization is not a machine verdict and cannot convert REJECT or INCONCLUSIVE into ACCEPT.

## 8. Failure and quarantine rules

- Missing required mapping or evidence: INCONCLUSIVE; quarantine dependent outputs.
- Known semantic mismatch, failed required proof/check, digest mismatch, unauthorized action or prohibited substitution: REJECT; quarantine affected artifacts and record a reason code.
- Tool unavailable, timeout or infrastructure failure: INCONCLUSIVE; do not relabel as design failure or pass.
- Approximation bound not composed or operating domain not covered: INCONCLUSIVE.
- Worker proposes a topology or embodiment without authority: reject that proposal as prohibited; do not let it mutate the approved task.
- Any upstream contract change creates a new version/digest and invalidates dependent downstream evidence until re-evaluated.

Partial output cannot progress through an acceptance gate unless a contract explicitly allows it and all dependencies remain quarantined.

## 9. Multi-agent division of labor

Specialist agents are proposal/review workers, not authorities. Suggested independent assignments:

**Formal lifting reviewer:** review semantic completeness, theorem statement quality, assumptions, proof dependencies, non-vacuity and abstraction leakage. Deliver a claim/assumption/obligation matrix and counterexamples. No hardware or topology selection.

**Physical lowering reviewer:** review component/port semantics, process/PDK constraints, layout and verification feasibility, model validity and physical uncertainty. Deliver a mapping-gap matrix and identify which claims require DRC/LVS, simulation or measurement. No change to upstream mathematical intent.

**Conductor/security reviewer:** attack trust boundaries, worker/verifier separation, artifact identity, custody, replay, nonce/revocation, verdict determinism and HOTL separation. Deliver concrete attack traces and testable invariants.

**Independent integration reviewer:** check that LiftPackage, EmbodimentContract, LoweringPackage and RefinementEvidencePackage compose without ambiguity, circular authority or untraceable obligations. Deliver schema conflicts, lifecycle gaps and adversarial examples.

Suggested independent LLM routing:
- Claude: threat-model and authority-boundary review.
- Gemini: formal/semantic contract review and counterexample search.
- Grok: physical lowering and PDK/port mapping review, constrained to supplied evidence.
- DeepSeek: protocol/state-machine and schema consistency review.

These are proposed assignments only; no external LLM has been invoked by this document. Any model output is untrusted review material. Conductor policy, repository evidence and human approval remain authoritative. Reviewers should receive the same pinned document set and separate factual findings from conjecture.

## 10. Acceptance criteria

Do not accept this contract until:
1. each handoff object has a canonical schema and stable identity rules;
2. obligation states and evidence classes have precise semantics;
3. every lowering mapping is traceable to an upstream obligation or explicit non-applicability;
4. exact/refinement/approximation semantics are unambiguous;
5. component and system error composition is defined;
6. stage names reconcile with existing lift/lower and G1–G4 contracts;
7. failure taxonomy, quarantine and retry semantics align with MachineVerdict;
8. trust boundaries and HOTL gates align with PRs #149–#154;
9. positive, negative and adversarial fixtures exercise each boundary;
10. independent review disagreements are resolved by evidence, not majority vote.

## 11. Current integration status

Relevant repository work remains separate and draft:
- PR #146: architecture-neutral video problem and independent Tian-inspired KKA exploration; latest build evidence must be checked against its current head before any pass claim.
- PR #147: obligation-tracing contract and diagnostic record; its stated checkpoint records a PR #146 build failure and skipped axiom audit.
- PR #148: workload-neutral lowering-contract refinement; draft and not CI-qualified.
- PR #149: Conductor internal architecture; draft and not implemented.
- PRs #151–#154: trust-boundary, synthetic regression, MachineVerdict and adversarial contract work; not production security qualification.
- PRs #155–#157: PIC101 formal/PDK exploration; limited formal/import/static-catalog evidence is not physical qualification.
- PR #158: PhysTian P0 import smoke passed narrowly; causal-response theorem route remains open.

These are not yet one integrated, accepted, executable flow. There is no production LiftPackage-to-LoweringPackage Conductor gate, no accepted cross-stage canonical schema, and no verified end-to-end refinement chain.

## 12. Proposed next work order

1. Freeze terminology and map existing lift/lower/G1–G4 stage names to this interface.
2. Obtain independent LLM reviews of this exact document with the same evidence packet.
3. Reconcile findings and revise the contract.
4. Draft minimal typed handoff schemas and positive/negative fixtures.
5. Only after schema review, propose a synthetic-only Conductor evaluator for identity, mapping coverage, obligation disposition and evidence completeness.
6. Continue the causal-response Route A API review and PIC101 fourth-port mapping as separate tracks; neither should block defining the generic interface, and neither should be silently used as proof of the other.

## 13. Non-authorization

This is a design contract and review assignment only. No implementation, merge, physical design, PDK execution, simulation, paid compute, foundry engagement, fabrication, measurement, tapeout or release is authorized. PR #149 remains draft and unmerged.
