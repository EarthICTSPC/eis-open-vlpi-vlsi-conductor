# EIS-PHYSICAL-LAYOUT-OPTIMIZER-001

**Status:** FROZEN — architecture baseline v0.1  
**Date:** 2026-12-09  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Branch:** `feat/eis-physical-layout-optimizer-001`

## 1. Purpose

Define a backend-independent, headless architecture that lowers a formally described photonic logical netlist into candidate physical layouts, verifies those layouts independently, and records reproducible evidence.

The architecture is an EIS design contract. It is not a claim that any candidate is fabrication-ready, foundry-qualified, optically performant, or a reproduction of another researcher's unpublished physical layout.

## 2. Governing principles

1. **Logical intent is authoritative.** The typed logical netlist and its declared requirements define what must be connected.
2. **Lowering is explicit.** Every physical constraint must be traceable to a logical requirement, technology rule, or clearly labeled EIS assumption.
3. **Hard constraints are not objectives.** A candidate violating a hard constraint is invalid regardless of its optimization score.
4. **Backend independence is mandatory.** No backend-specific object may become the canonical logical or constraint representation.
5. **Independent verification is required.** A backend's successful export is not, by itself, evidence that geometry or connectivity is correct.
6. **Headless automation is the default.** GUI interaction is not part of the required design or CI path.
7. **Evidence governs claims.** Solver success, layout generation, numerical tests, physical measurement, and foundry qualification remain distinct evidence classes.
8. **Cost is gated.** The initial experiment is local/offline; no cloud solver, FlexCredits, paid service, or foundry PDK access is authorized by this contract.

## 3. System architecture

### L0 — Typed logical netlist (Lean 4)

Canonical representation of component kinds, typed optical/electrical ports, port directionality, instances, and connections.

Lean 4 is responsible for properties that can be established at the logical level, including:
- every referenced instance and port exists;
- port kinds and directions are compatible;
- required ports are connected according to the declared contract;
- connection endpoints are well-formed;
- declared topology invariants hold.

A Lean proof establishes properties of the encoded model. It does not prove that a physical layout implements the model unless the lowering and physical semantics are also formalized and linked by a proved correspondence.

### L1 — Constraint-lowering compiler

Transforms the logical netlist plus a versioned technology/constraint profile into a backend-neutral physical constraint representation.

The representation must distinguish:
- **hard constraints:** waveguide width, minimum bend radius, minimum spacing, keep-outs, layer assignment, port alignment, and required connectivity;
- **objectives:** footprint, path length, crossings, estimated loss, electrical route length, thermal separation, and other scored preferences;
- **unknowns:** values not supplied by a source or an explicitly approved EIS assumption.

No technology value may be silently invented. Exact numeric values and units must be explicit. Where a fabrication grid is not specified by the technology contract, the lowering layer must not invent one.

### L2 — Physical layout optimizer

Consumes the backend-neutral constraint representation and produces one or more candidate placements, orientations, routes, and geometric shapes.

The optimizer may use heuristic or combinatorial methods. It must report:
- input contract and technology-profile identifiers;
- candidate identifier and deterministic seed, where applicable;
- hard-constraint violations;
- objective values and units;
- runtime and resource use;
- unresolved constraints and assumptions.

An optimizer score cannot override a hard-constraint violation.

### L3 — Backend adapters

Adapters translate the backend-neutral representation to and from layout engines.

Initial backend policy:
- **gdsfactory:** first executable backend for the initial experiment because it is already available in the EIS workflow;
- **PhotonForge:** bounded API capability comparison; do not make it a required dependency or assume feature parity;
- **Nazca:** evaluate as an additional open alternative after the first baseline;
- **KLayout:** independent layout inspection and connectivity/geometry verification, not the canonical optimizer or source of logical intent.

Backend-specific APIs, component factories, and technology objects remain behind adapters. The architecture must permit backend replacement without changing the Lean logical netlist contract.

### L4 — Independent verification

Verification must not rely solely on the same backend operation that generated the candidate.

For the initial experiment, verify:
- GDS export and independent reopen;
- non-empty geometry and expected top-level structure;
- extracted/inspected ports and connectivity against the logical specification;
- declared hard constraints that can be checked from the exported geometry;
- netlist-to-layout correspondence, with limitations recorded.

KLayout is the preferred independent inspection path. If a required check is unavailable, report it as UNKNOWN rather than treating export success as proof.

### L5 — Evidence and CI

GitHub Actions is the reproducible execution and evidence record.

Each candidate report should include:
- source revision and clean input identifiers/hashes;
- Lean toolchain and dependency versions;
- constraint-profile version;
- backend and version;
- generated GDS/OASIS artifact hash;
- verification results and limitations;
- objective metrics, runtime, and resource accounting;
- evidence labels such as SOURCE_REPORTED, DERIVED, ASSUMED, SIMULATED, MEASURED, FORMALLY_PROVED, NUMERICALLY_TESTED, and UNKNOWN.

## 4. MCP / Conductor interface

MCP is a first-class orchestration interface and a force multiplier for the Conductor, not a substitute for the compiler, optimizer, backend, or verifier.

The Conductor should expose bounded, typed, asynchronous operations for:
- validating a logical netlist;
- lowering requirements;
- generating or inspecting candidate layouts;
- retrieving artifacts and evidence;
- checking run state and cancellation where supported.

The interface must preserve request identity, idempotency, admission limits, explicit resource budgets, and structured results. Concurrent tool execution must be tested for actual overlap and bounded resource use; package import or tool discovery alone is insufficient evidence of concurrency.

No MCP operation may bypass authorization, cost gates, or evidence recording. GUI-driven design is not a required path.

## 5. Initial experiment: EIS-LOGICAL-TO-PHYSICAL-001

The first experiment is deliberately small: one generic MZI logical topology, with no Tian-specific geometry claim.

### Input

- one optical input;
- one 1×2 splitter;
- two optical arms;
- one declared phase-shifter element on a specified arm;
- one 2×2 combiner;
- one or two declared optical outputs as required by the chosen MZI abstraction;
- explicit typed port connectivity;
- a minimal EIS constraint profile whose values are labeled SOURCE_REPORTED, ASSUMED, or UNKNOWN.

The experiment must not import or infer Tian's unpublished physical port map, exact MMI dimensions, route geometry, heater placement, or foundry layer map.

### Execution sequence

1. Encode and validate the logical topology in Lean 4.
2. Prove the selected logical well-formedness/connectivity invariants.
3. Lower the graph to a backend-neutral constraint document.
4. Generate a candidate layout with gdsfactory.
5. Export GDS and reopen it independently.
6. Use KLayout for independent inspection/connectivity checks where supported.
7. Record a bounded PhotonForge API comparison as a separate capability result; it is not a pass/fail dependency for the baseline.
8. Record Nazca as a later open-backend evaluation, not a blocker for this first experiment.

### Acceptance

- Lean 4 checks pass for the declared logical invariants.
- Lowering output is deterministic for identical inputs, or any nondeterminism is explicitly identified.
- gdsfactory generates and exports a candidate without GUI interaction.
- Independent reopen succeeds.
- Available geometry/connectivity checks agree with the logical specification; unavailable checks are explicitly UNKNOWN.
- The report records source revision, versions, hashes, assumptions, violations, objective metrics, and runtime.
- No FDTD, Tidy3D cloud run, FlexCredits, paid service, foundry PDK, or fabrication claim.

## 6. Out of scope

- Reproducing the Tian et al. chip or asserting access to its unpublished GDS/physical port map.
- FDTD, circuit-performance qualification, thermal simulation, or measured optical performance.
- Foundry-specific DRC/LVS signoff or fabrication qualification.
- A new general-purpose GDS engine.
- GUI-based manual placement/routing as a required workflow.
- Selecting a single commercial backend as a permanent architectural dependency.
- Unbounded VLPI/VLSI optimization or production-scale scheduling in the first experiment.

## 7. Change control

This v0.1 document is the architecture baseline for the experiment branch. Changes to layer boundaries, backend policy, verification independence, MCP execution boundaries, or cost gates require an explicit contract revision and recorded rationale. Experiment implementation may reveal gaps; it must not silently redefine this contract.

## 8. Acceptance record

- Architecture baseline: FROZEN v0.1.
- Human-author review: pending Art Scott's review of the committed artifact.
- Implementation status: not yet demonstrated by this document.
- Physical/foundry qualification: NOT CLAIMED.
