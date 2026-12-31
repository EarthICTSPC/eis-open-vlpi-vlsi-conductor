# EIS-TIAN-LEAN-PARALLEL-SEMANTICS-001 — Formal Semantics for Tian KKA Parallel Resources

**Status:** DRAFT / RESEARCH ONLY / NOT APPROVED FOR IMPLEMENTATION  
**Owner:** Earth ICT, SPC (EIS)  
**Parent:** EIS-SPECIALIST-PLUGIN-ARCHITECTURE-001  
**Related:** EIS-KKA-001; EIS-TIAN-KKA-G0-CLAUDE-LEAN4-001; EIS-TIAN-KKA-PARALLEL-FABRIC-RESEARCH-001  
**Purpose:** Define a minimal Lean formalization programme for parallel resources, scheduling, allocation, and semantic refinement without prematurely asserting physical performance.

## 1. Executive decision

EIS should not introduce one monolithic `TianParallelism` type. It should define a small family of composable types and predicates, each tied to a specific semantic or physical resource boundary.

Lean has no single built-in type that means photonic hardware parallelism. Lean's dependent type system can represent finite indexed resources, vectors, graphs, schedules, allocations, and proof obligations. Lean 4's task/runtime facilities concern execution of Lean programs and elaboration; they are not a model of photonic concurrency.

This specification separates:

1. **Mathematical concurrency:** independent operations in a mathematical model.
2. **Execution concurrency:** software/runtime scheduling.
3. **Physical parallelism:** simultaneous optical/electrical resources and their limits.

The first specialist milestone is a finite, technology-neutral resource model. Physical resource parameters remain explicit assumptions until sourced from simulation, measurement, or a PDK.

## 2. Lifting and lowering boundary

### 2.1 Lifting — physics and mathematical foundations

Lifting establishes the models, equations, domains, assumptions, and conditions under which a proposed operation is valid.

Candidate reusable foundations:
- complex fields and conjugation;
- coherent superposition and interference;
- linear algebra and finite-dimensional maps;
- graph and resource theory;
- error metrics and conditional bounds;
- parameterized physical-response models.

Lean may prove identities and conditional theorems over these models. It does not establish that a real device satisfies assumed model parameters.

### 2.2 Lowering — architecture and implementation

Lowering maps a frozen mathematical operation into finite resources, schedules, topology, netlists, PDK cells, and layout.

Lean may prove:
- resource indices are valid;
- allocations satisfy declared constraints;
- exclusive resources are not double-booked;
- connectivity obligations hold;
- lowering preserves declared semantics;
- error bounds follow from explicit assumptions.

DRC, LVS, electromagnetic/thermal simulation, and physical measurement supply different evidence. A Lean proof cannot replace them.

### 2.3 Refinement obligation

For an ideal implementation, prove a commuting semantic relation such as:

`∀ x ∈ D, implementation(x) = specification(x)`

For an approximate implementation, prove a conditional bound:

`∀ x ∈ D, distance(implementation(x), specification(x)) ≤ ε`

The domain, distance, units, precision, and assumptions must be frozen. Physical evidence is still required to establish that a real implementation meets the model assumptions.

## 3. Proposed type families

Names below are proposed namespaces, not existing EIS declarations. The implementation should reuse Mathlib and existing EIS definitions where appropriate.

### 3.1 Core mathematical resources

- `Tian.Lane (n : Nat) := Fin n`: finite lane identity.
- `Tian.LaneVector (n : Nat) (α : Type) := Fin n → α`: values indexed by lanes.
- `Tian.OpticalField`: a distinct wrapper or structure for a complex field and its declared convention.
- `Tian.DetectorValue`: a distinct real-valued detector quantity, not implicitly interchangeable with an optical field.
- `Tian.WavelengthChannel`: a typed channel identity plus declared wavelength metadata.
- `Tian.TimeSlot`: a typed temporal resource index.
- `Tian.ComputeTile`: tile identity and declared capabilities.

Do not encode units, calibration, or physical validity merely as comments. Use explicit structures and predicates when they affect theorem validity.

### 3.2 Fabric and connectivity

Represent a fabric as a finite set of resources with typed ports and a connectivity relation or graph. The initial abstraction must support:
- resource identity and resource kind;
- port identity and direction;
- endpoint compatibility;
- connectivity paths;
- capacity and exclusivity declarations;
- optional hierarchy (lane, tile, package, interposer).

Do not select mesh, star, ring, torus, or wafer topology in this specification.

### 3.3 Scheduling and allocation

A schedule maps operations to resource/time assignments. An allocation maps logical operations or logical lanes to physical resources.

Required predicates include:
- resource capability compatibility;
- capacity compliance;
- mutual exclusion for resources declared exclusive;
- time-slot validity;
- dependency/order preservation;
- no duplicate allocation where injectivity is required;
- communication/connectivity availability.

Concurrency is derived from the declared conflict and dependency relations. Do not assume that distinct lane indices imply physically independent resources.

### 3.4 Parallelism modes

Represent spatial, wavelength, and temporal resources as distinct dimensions. A composite configuration may combine them only through an explicit mapping and shared-resource constraints.

Do not infer that (N_s N_\lambda N_t) is achievable useful concurrency. Source power, routing, modulators, detectors, electronics, memory, calibration, thermal limits, and control bandwidth may constrain the combined configuration.

## 4. Minimal Lean module plan

Proposed dependency direction:

```text
PhysLibAlpha/
  ComplexFields/
  LinearAlgebra/
  GraphTheory/
  ErrorBounds/

PhysTianLib/
  OpticalField/
  Detector/
  PhaseControl/
  MaterialResponse/

TianKKA/
  Operator/
  TensorSemantics/
  ParallelResources/
  Fabric/
  Scheduling/
  Allocation/
  Refinement/
```

Responsibilities:
- `PhysLibAlpha`: reusable mathematics and physics abstractions.
- `PhysTianLib`: Tian-relevant device and measurement boundaries, parameterized by sourced data.
- `TianKKA`: workload/operator semantics and its mapping to resources.

Avoid cyclic dependencies. The workload layer may depend on physics foundations; foundations must not depend on a specific KKA topology.

## 5. Initial proof assignments

### LEAN-001 — Operator foundations

Prove the scalar complex interference identity and invariants under the EIS convention. Keep total intensity and signed cross-term types/functions distinct. Prove linear reassociation only under explicit linearity and dimension hypotheses. Do not invent tensor-level KKA semantics.

### LEAN-002 — Parallel resource representation

Define finite lane identities and resource kinds. Prove index validity, finite cardinality facts, and typed compatibility. Demonstrate that lane count is not itself a physical throughput theorem.

### LEAN-003 — Scheduling

Define operations, dependencies, resource requirements, time slots, and conflicts. Prove that schedules satisfying the conflict-free predicate do not assign mutually exclusive operations to the same resource at overlapping times. State whether time is discrete or abstract before implementation.

### LEAN-004 — Allocation

Define a mapping from logical operations to physical resources. Prove capability compatibility and injectivity only where the contract requires unique resources. Include counterexamples showing why injectivity is not universally required (e.g. time-multiplexed reuse).

### LEAN-005 — Refinement

Define a relation between high-level operation semantics and lower-level scheduled implementation semantics. Prove exact semantic preservation for an ideal model, then formulate approximate refinement with an explicit metric and assumptions. Do not claim measured device conformance.

## 6. Claude + Lean 4 execution protocol

Claude's first task is a **formalization audit**, not a full chip model.

1. Read this specification and the pinned EIS KKA contract.
2. Confirm exact Lean version, Mathlib revision, OS/runtime, and executable access.
3. Identify existing EIS/Mathlib definitions to reuse.
4. Return a theorem/definition inventory and blockers before coding.
5. Propose minimal modules and dependencies.
6. After EIS review, implement LEAN-001 and LEAN-002 first.
7. Compile locally with the pinned project; preserve exact commands, stdout/stderr, and exit codes.
8. Submit a patch on a separate branch. Do not merge or alter canonical branches.
9. EIS CI independently builds the exact commit. A local success is not a hosted CI result.

Claude must report all `sorry`, axioms, `unsafe`, noncomputable declarations, unproved obligations, and external assumptions. No theorem may silently encode an empirical fact as an axiom.

## 7. Evidence classification

Every result receives one of:
- `PROVED_KERNEL`: checked by the Lean kernel under the recorded project/toolchain;
- `AXIOMATIZED_ASSUMED`: depends on explicitly listed axioms/assumptions;
- `SORRY_OR_OPEN`: contains admitted or incomplete proof obligations;
- `BLOCKED`: required definitions or decisions are missing;
- `NOT_RUN`: no execution evidence.

Also record source commit, file digest, Lean version, Mathlib revision, command, exit status, CI run URL where applicable, theorem dependencies, and proof inventory.

## 8. Non-claims and guardrails

This specification does not claim:
- a complete Tian tensor operator has been frozen;
- spatial, wavelength, and temporal concurrency multiply without bottlenecks;
- a Lean resource model proves physical speed, power, phase stability, yield, or manufacturability;
- a particular fabric topology is selected;
- any simulation, paid tool, foundry service, fabrication, or cloud credit is authorized;
- Claude has been connected, dispatched, or has executed Lean code;
- G0 has passed or KKA is equivalent to SoftMax attention.

No paid Synopsys, Ansys, FlexCompute, or other simulation execution is authorized by this document.

## 9. Acceptance gates

- **P0 — Specification review:** terms, abstractions, and proof boundaries reviewed by EIS.
- **P1 — Lean audit:** Claude returns environment confirmation, module plan, theorem inventory, and blockers.
- **P2 — Core proof:** scalar interference and linear-algebra foundations compile under the pinned EIS toolchain.
- **P3 — Resource model:** finite resources, typed capabilities, and basic fabric relations compile and are reviewed.
- **P4 — Scheduling/allocation:** conflict, dependency, capacity, and allocation properties are proved.
- **P5 — Refinement:** semantic preservation is established for a frozen abstract mapping.
- **P6 — Physical correlation:** separate simulation/measurement evidence tests the assumptions of the physical model.

Passing a gate does not imply passing a later gate.

**EIS principle:** Theory once. Engineering many times. Evidence every time.
