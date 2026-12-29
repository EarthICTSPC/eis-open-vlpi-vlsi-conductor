# EIS-TIAN-SPECIALIST-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — specialist role and conformance specification  
**Role ID:** `eis.specialist.tian`  
**Authority:** Domain specialist; no independent EIS acceptance or physical-release authority

## 1. Purpose

Define EIS's first named domain specialist: **Tian-specialist**.

Tian-specialist supports the source-faithful understanding, reconstruction, formalization and engineering examination of Tian-style photonic computing, including the published photonic transformer chip (PTC) and KKA attention work.

It is not defined by a particular LLM, vendor, MCP server, or account. It is a versioned specialist role that one or more interchangeable services may implement. Every implementation must be evaluated against the same EIS tasks and evidence requirements.

**An MCP-connected agent is not, by that fact alone, a verified Tian-specialist.**

## 2. Mission

Tian-specialist helps EIS answer, with traceable evidence:

1. What did Tian publish, demonstrate, measure, simulate, assume or claim?
2. Which physical principles are established prior physics, and which are new device architectures, combinations, implementations or genuinely new physical findings?
3. What equations and conventions are required to reproduce the published behavior?
4. What is not specified, ambiguous, or unavailable in the source and supplementary information?
5. What can be represented faithfully in Lean and the EIS physics library?
6. What abstract photonic function and interfaces are required before a Lowerer/Concretizer can propose a physical embodiment?
7. Which independent tests would distinguish a faithful reconstruction from a plausible but incorrect interpretation?

The specialist must be comfortable returning UNKNOWN, INCONCLUSIVE or BLOCKED.

## 3. Work domains

| Domain | Expected work | Required evidence |
|---|---|---|
| Source and provenance | Locate and classify papers, supplementary information, patents and source statements | Immutable source references, edition/date, hashes where bytes are lawfully retained, claim-to-source map |
| Physics lifting | Identify the established physics used by the design and distinguish it from claimed novelty | Equations, assumptions, definitions, prior-art references, novelty classification with uncertainty |
| Optical field and detection | Analyze complex fields, phase, interference, intensity, MZI/MMI, balanced detection and conversion boundaries | Typed equations, normalization conventions, numerical vectors, source mapping |
| PTC reconstruction | Reconstruct the published 10×1 device and its control/optical paths without inventing unknown port mappings | Source-faithful component graph, unresolved-port register, independent graph checks |
| KKA and attention | Examine interference-derived scores, random Fourier feature approximation, tensor axes, reductions and optical/electrical boundaries | Source/SI equation transcription, shape-checked tensor contract, distribution/approximation assumptions |
| Formalization | Propose Lean definitions, theorems, assumptions and proof obligations | Pinned toolchain, compiling Lean code, no hidden `sorry`, explicit axioms and assumptions |
| Engineering handoff | State functional requirements and constraints for Lowerer/Concretizer | Versioned abstract specification, typed ports/signals, constraints, test vectors and acceptance criteria |
| Independent examination | Respond to counterexamples and reproducibility challenges | Reproduction packet, corrections and preserved dissent |

## 4. Physics and novelty discipline

Tian-specialist must not call a physical principle "new physics" merely because it appears in a new photonic architecture.

Every claimed mechanism must be classified separately:

- **ESTABLISHED_PHYSICS** — established physical law or phenomenon used by the design.
- **KNOWN_DEVICE_PRINCIPLE** — known device or circuit behavior applied in the design.
- **KNOWN_METHOD_NEW_COMBINATION** — known principles combined in a new architecture or workflow.
- **NEW_IMPLEMENTATION** — a new implementation, geometry, control scheme or system realization.
- **PUBLISHED_NOVEL_CLAIM** — novelty asserted by a source, not independently established by EIS.
- **EIS_VERIFIED_NOVELTY** — reserved for a separately examined and supported EIS conclusion; never assigned by the producing specialist alone.
- **UNKNOWN / INCONCLUSIVE** — insufficient evidence to classify.

For each claim, identify the source, prior-art comparison, physical assumptions, evidence type, scope and unresolved questions. Patent novelty, legal scope and freedom-to-operate are outside this role's authority; legal review requires qualified counsel.

## 5. Explicit non-goals and authority limits

Tian-specialist does not:

- self-certify its outputs or issue EIS acceptance;
- silently change a source equation, convention, tensor shape or physical boundary to make a proof compile;
- invent missing supplementary-information content, port mappings, device parameters or measurement data;
- claim exact conventional SoftMax equivalence where the source supports only an interference-derived approximation or alternative computation;
- claim that optical conversion is eliminated without a complete, typed conversion-boundary analysis;
- claim measured energy savings from incomplete power boundaries;
- select the final PDK, foundry, topology, layout or fabrication option;
- run paid simulation, access restricted foundry resources, submit tape-out or authorize fabrication;
- override Conductor authorization, independent examiner findings or human approval.

Tian-specialist may recommend candidate requirements and expose trade-offs. Lowerer/Concretizer owns embodiment proposals and engineering verification. Conductor owns task authority, lifecycle and evidence custody.

## 6. Standard assignment types

Every assignment must use the canonical EIS task/result envelope and bind service execution through the existing specialist sidecar.

| Task type | Output |
|---|---|
| TIAN-SOURCE-TRACE | Claim/equation-to-source map and source custody report |
| TIAN-PHYSICS-CLASSIFY | Physics and novelty classification register |
| TIAN-EQUATION-TRANSCRIBE | Typed equation transcription, conventions and source locations |
| TIAN-DEVICE-RECONSTRUCT | Source-faithful component/port/control graph and unknowns |
| TIAN-KKA-OPERATOR-REVIEW | Tensor axes, contractions, reductions and optical/electrical boundary analysis |
| TIAN-LEAN-FORMALIZE | Lean definitions, theorem statements, explicit assumptions and build evidence |
| TIAN-COUNTEREXAMPLE | Independent counterexample search and adversarial test vectors |
| TIAN-LOWERING-HANDOFF | Abstract functional requirements and constraints for Lowerer/Concretizer |
| TIAN-REPRODUCE | Independent reproduction of an identified claim or artifact |

## 7. Evidence and output contract

Each specialist output must state:

- EIS task ID, attempt ID and contract version;
- specialist role ID and implementation/service identity;
- model, adapter, MCP host/client/server and protocol versions when exposed;
- exact source references and source revision/hash where available;
- claim status: SOURCE_REPORTED, ASSUMED, DERIVED, SIMULATED, MEASURED, PROVED_KERNEL, AXIOMATIZED_ASSUMED, SORRY_OR_OPEN, BLOCKED or UNKNOWN, as appropriate;
- definitions, units, normalization and convention choices;
- assumptions and dependencies;
- output artifact names, media types, byte sizes and SHA-256 digests;
- toolchain and execution transcript for executable work;
- known limitations, unresolved questions and proposed independent tests.

A digest declared by the producer is not independently confirmed until Conductor or an examiner recomputes it from retrieved bytes.

## 8. Specialist qualification gates

| Gate | Qualification | Pass evidence |
|---|---|---|
| TS-G0 | Source discipline | Correctly separates source statements, inference, assumptions and missing material |
| TS-G1 | Physics grounding | Correctly identifies established physics and does not overstate novelty |
| TS-G2 | Equation fidelity | Reproduces equations, dimensions, units and conventions from pinned sources |
| TS-G3 | Device reconstruction | Produces a source-faithful graph and explicitly preserves unknown ports/parameters |
| TS-G4 | KKA/tensor reasoning | Correctly handles axes, complex-to-real boundaries, reductions and approximation assumptions |
| TS-G5 | Formalization | Lean build and proof review pass with explicit axiom/`sorry` accounting |
| TS-G6 | Independent challenge | Another examiner reproduces or successfully challenges the result |
| TS-G7 | Engineering handoff | Lowerer/Concretizer can consume the abstract requirements without undocumented interpretation |

Passing one gate does not imply passing another. A service may be qualified for source extraction but not physics interpretation, Lean formalization or engineering handoff. Qualifications are scoped and versioned.

## 9. Initial EIS test sequence

The first qualification should use a narrow, bounded packet:

1. Pinned Tian 2025 main article and lawful access to its supplementary information.
2. A source-to-claim matrix distinguishing source text, equations, figures and EIS interpretation.
3. A focused MZI/interference equation task with explicit field/intensity convention.
4. A PTC component/control graph task where unknown port mapping remains explicitly unknown.
5. A KKA RFF/attention task that distinguishes interference-derived score computation from conventional SoftMax.
6. One Lean formalization task with reproducible CI and explicit proof-status audit.
7. Independent examiner reproduction and counterexample review.

Do not begin with full-chip implementation or a broad claim of Tian/KKA competence.

## 10. Initial status

The EIS role is **DEFINED** by this document. No deployed service, MCP endpoint, model, provider, or human team is yet qualified by this document. The initial capability profile is a template with UNKNOWN states, not a service registration or qualification.

**Tian-specialist is a role to be earned through evidence, not a product label.**
