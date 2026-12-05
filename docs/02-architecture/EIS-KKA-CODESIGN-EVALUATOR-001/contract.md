# EIS-KKA-CODESIGN-EVALUATOR-001
## Evaluator and Contract Architect

**Version:** 0.2.0  
**Status:** DRAFT — review revision incorporating Gemini and DeepSeek peer reviews; not frozen  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Branch:** `eis-kka-codesign-evaluator-001`  
**Owner:** Earth ICT, SPC (EIS)

**Research basis**
- Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX (2025), DOI: 10.1186/s43074-025-00182-7.
- Feng et al., *Accelerating the Inference Era with AI-Driven, Globally Optimized HW/SW Co-Design* (NeurIPS 2026 submission; CHEETAH).

---

## 1. Mission

EIS investigates whether an automated, formally reasoned, electronically and photonic co-designed inference system can reduce the energy and carbon burden of useful ICT inference.

The research objective is not peak optical TOPS/W in isolation. It is useful inference delivered at measured or defensibly modeled quality, latency, availability, and total-system energy, with a traceable ICT CO2e trajectory.

Working description:

> G&O ICT: demonstrate, with reproducible evidence, whether automated, formally checked co-design of dynamic electronic–photonic inference can reduce primary energy and operational CO2e per accepted useful inference relative to a declared electronic baseline, within a declared system boundary.

This is the bounded, testable evaluator objective. The broader “first fuel-energy-efficient inference” framing remains an EIS research ambition, not a verified performance claim. Primary energy is the headline energy basis; site electricity and conversion assumptions must be reported so the primary-energy calculation is reproducible. Operational CO2e is distinct from embodied/lifecycle CO2e.

## 2. Research question and system boundary

Can EIS co-design:
1. an electronic VLSI subsystem for I/O, data movement, programming, calibration, control, conversion, and post-processing;
2. a photonic subsystem implementing validated Tian-style Kramers–Kronig attention (KKA) operations;
3. the interface and schedule joining them; and
4. the model, optimization, verification, and CI infrastructure needed to evaluate the complete system?

The electronic and photonic subsystems are not independently optimized and then loosely connected. Their interface, resource contention, conversion boundaries, timing, and energy costs are part of the design problem.

### 2.1 Electronic VLSI responsibilities

Candidate responsibilities include host interfaces, tensor ingestion, buffering, operand preparation, DAC/ADC, drivers, modulators, PIC programming, phase/amplitude control, calibration, synchronization, scheduling, monitoring, detector readout, accumulation, reductions, error handling, memory, and output delivery.

The computation graph—not this candidate list—determines which functions are required and where they execute.

### 2.2 Photonic KKA responsibilities

The photonic model must represent the actual selected topology and validated KKA computation, including complex fields, amplitude–phase coupling, coherent interference, signed real-part extraction, optical distribution, propagation, loss, detection, reconfiguration, and operating-regime-dependent nonidealities.

Do not substitute a generic MZI mesh for Tian's published architecture without an explicit, separately reviewed architecture proposal.

### 2.3 Interface responsibilities

The interface is a first-class contract. It must specify signal and tensor semantics, formats, amplitude/phase/power conventions, wavelengths and modes where applicable, ports, fanout, timing, clocks, synchronization, programming transactions, calibration, conversion, detector polarity, error budgets, reset, fault detection, and recovery.

Unknown interface details remain `UNRESOLVED`; they are not filled with plausible-sounding values.

## 3. Do not assume static weights

The evaluator must not assume static weights, static optical programming, or a weight-stationary execution model.

It must distinguish at least:

- **Dynamic input operands:** input values change between examples, tokens, or computation steps.
- **Static model parameters:** weights remain fixed during a declared inference interval.
- **Reloadable weights:** weights can be changed between requests or batches, with a measured or modeled reload cost.
- **Runtime-programmable weights:** weights can change during an inference or schedule, subject to physical programming bandwidth, precision, settling time, and energy.
- **Dynamic optical state:** phase, amplitude, attenuation, routing, or other PIC settings change during operation.
- **Trainable/updateable parameters:** the system supports an explicitly defined update rule, gradient or alternative learning path, and update semantics.

These categories are not equivalent. A programmable photonic element does not prove arbitrary, fast, low-energy dynamic-weight support.

Every candidate must declare:
- which tensors/parameters are static, reloadable, or runtime-dynamic;
- when each update occurs;
- update bandwidth, precision, latency, energy, and settling constraints;
- whether updates interrupt or overlap useful computation;
- calibration requirements after updates;
- storage location and data movement;
- the effect on end-to-end energy, latency, accuracy, and throughput.

If a source paper does not establish a capability, label it `UNRESOLVED` or `ASSUMED`, not `SOURCE_REPORTED`.

### 3.1 Versioned parameter state and legal reads

A parameter/optical-programming version is a first-class state object, not a Boolean `dynamic` flag. The minimum interface record is defined in `parameter-state.schema.json` and includes:
- `parameter_version_id`;
- `parameter_mode` and `parameter_payload_ref` (or an explicitly declared payload digest/reference);
- `commit_time_ns`;
- `settling_complete_time_ns`;
- `calibration_status` and, when required, calibration evidence reference;
- `valid_from_ns` and `valid_until_ns`;
- `provenance` and evidence reference.

The lifecycle distinguishes requested, programmed, committed, settled, calibrated, valid, superseded, and invalid states. A transaction may read a version only after commit and settling, while it is within its validity interval, and when the calibration policy required by that operation is satisfied. Programming capability does not itself establish calibration or physical settling. The reference model checks declared timestamps and state; physical evidence must validate the corresponding hardware behavior.

Each computation records the exact parameter version it read. The validator rejects stale, uncommitted, unsettled, uncalibrated-when-required, expired, or unknown versions. Time values are monotonic integer nanoseconds in the reference transaction; a later clock-domain refinement must state how those timestamps map to hardware clocks.

## 4. Workload and useful-inference contract

Every comparison must declare a workload profile, including model and version, tensor shapes, sequence lengths, batch size, prefill/decode or other phase, precision, output quality metric, request rate, concurrency, and service constraints.

Report separately:
- accepted useful tokens or transformations per second;
- latency distribution, not only ideal service time;
- energy per accepted useful token/transformation;
- task-level quality and numerical error;
- energy spent on calibration, reconfiguration, retries, and failed work;
- total-system power and energy.

Do not compare peak optical operations with electronic useful-token throughput as though they were the same metric.

## 5. Energy and CO2e accounting

The declared boundary must include every required component or explicitly identify exclusions:

- optical sources and wall-plug conversion;
- modulators, drivers, DACs, ADCs, detectors, and TIAs;
- PIC phase control, thermal tuning, and calibration;
- optical splitting, coupling, propagation, and distribution loss;
- electronic compute, memory, buffering, and data movement;
- host interface, control, monitoring, and synchronization;
- cooling, power conversion, and facility overhead where included.

Report energy first in physical units with a clear measurement boundary. Report operational CO2e separately using a named electricity-carbon-intensity source, location, time interval, and accounting method. Embodied carbon, fabrication, packaging, and equipment lifecycle impacts must be separately scoped rather than silently omitted from a broad lifecycle claim.

A carbon-intensity assumption is not a measurement of system energy. A low-carbon electricity supply does not make an inefficient design energy-efficient.

### 5.1 Baseline, normalization, and amortization

Every comparative claim must name its baseline (at minimum, the declared electronic digital accelerator baseline for the primary objective), baseline revision/configuration, workload, accepted-quality criterion, precision, throughput/service target, measurement boundary, and normalization method. Comparisons across mismatched workload, quality, precision, or boundary conventions are inadmissible.

Report site electricity and primary energy separately, including the conversion factors and source used for primary energy. Report operational CO2e using a declared electricity carbon-intensity basis, geography, time interval, and accounting method. Embodied carbon is a separate lifecycle ledger and must not be implied by operational CO2e.

Calibration and reconfiguration costs must be reported both unamortized and amortized. The amortization denominator must be explicit (requests, accepted tokens, batch, burst, or declared operating interval); downtime and lost throughput must remain visible rather than being hidden in an energy-only average. Idle/standby, cooling, power-delivery overhead, retries, and failed work must be included or explicitly excluded with rationale.

## 6. CHEETAH relationship and optimization discipline

CHEETAH is a methodological reference for joint hardware/software decisions, resource coupling, scheduling, optimization certificates, and an LLM outer-loop proposer. Its electronic cost model, LP formulation, coefficients, and certificates do not automatically transfer to KKA or photonic hardware.

EIS must first recover the computation graph, interface, and physical model. Only then may it select among LP, MILP, convex relaxation, nonlinear optimization, calibrated lookup tables, surrogate models, or external simulation.

Every relaxation must document its domain, assumptions, approximation error, and certificate scope. A certificate for a declared LP is not a certificate for the full nonlinear physical system or for globally optimal discrete hardware.

## 7. Lean 4 formalization strategy

EIS should create a Lean 4 model of the *mathematical contract and selected proof obligations* of CHEETAH-inspired co-design, extended for the KKA/electronic–photonic system. This is not initially a rewrite of CHEETAH's production optimizer or solver.

Formalization milestones:

Initial module responsibilities (implemented incrementally, only as required by a proof obligation): `Units.lean` (dimensions and unit consistency), `Assumptions.lean` (model scope and explicit assumptions), `Evidence.lean` (provenance/evidence classes), `Quality.lean` (accepted-useful-inference predicate), `Parameters.lean` (versioned parameter state), followed by `Graph.lean`, `Schedule.lean`, `Interface.lean`, and `Certificate.lean`. This is a target decomposition, not a claim that these modules already exist.

**L0 — Mathematical vocabulary**
- finite typed computation graphs;
- operations, tensors, dependencies, and resource demands;
- candidate hardware configurations;
- schedules and resource capacities;
- static/reloadable/runtime-dynamic parameter classifications;
- explicit cost and feasibility predicates.

**L1 — Interface transaction**
- typed input and output states;
- legal controller/PIC state transitions;
- transaction preconditions and postconditions;
- conservation/consistency properties appropriate to the declared reference model;
- failure, timeout, and invalid-state behavior.

**L2 — Optimization semantics**
- define the feasible set and objective independently of any solver;
- define relaxation and integral candidate semantics separately;
- prove only scoped mathematical claims, such as feasibility preservation or valid lower/upper bounds under explicit assumptions.

**L3 — Certificate checking**
- define a small, deterministic certificate format;
- independently check certificate claims in Lean or a trusted checker with a formally specified interface;
- distinguish solver output from proof-checked evidence.

**L4 — Hardware refinement**
- connect selected interface and control properties to synthesizable RTL;
- use formal verification for safety, liveness, and functional properties;
- record assumptions about analog/PIC blocks explicitly as environment contracts or black-box assumptions.

First nontrivial theorem candidate: under the declared abstract scheduler and clock model, every operation that reads parameter version `v` reads it only after `v` is committed and settled, within its validity interval, and after required calibration is satisfied. This theorem is about schedule/state consistency, not physical settling time or calibration accuracy.

Certificate checking must distinguish an LP/relaxation bound from an integral candidate and from a replayed candidate. A solver's JSON assertion is not a certificate: the emitted witness and its checker semantics must be specified so the checker can independently verify the claimed bound under declared assumptions. Do not claim global discrete or physical optimality from a relaxation certificate.

Lean can prove properties of the formal model and certificate checker. It cannot establish that the model accurately represents a physical PIC without validated model-to-device evidence. Lean is not a replacement for numerical optimization, FDTD, circuit simulation, synthesis, or measurement.

## 8. Aristotle / Harmonic integration

Aristotle may be evaluated as an optional formal-verification assistant for supported electronic code or RTL. It is not the source of truth: Lean's kernel or the declared verification flow checks proof artifacts, and human review approves the intended properties and assumptions.

The EIS repository must remain buildable and testable without a paid or hosted Aristotle service. Any Aristotle task must be pinned to a commit, state the properties and assumptions, preserve generated artifacts, and report `PROVED`, `REFUTED`, or `UNRESOLVED` per property. No hosted run may be required for ordinary deterministic CI unless explicitly authorized.

## 9. LLM strategy

Do not create or fine-tune a new Tian-specialized LLM as the first step.

Start with a model-agnostic, source-grounded KKA co-design agent using:
- frozen source and contract bundles;
- explicit evidence labels;
- typed candidate schemas;
- bounded proposal actions;
- deterministic validators and evaluators;
- a reproducible experiment ledger;
- human approval for contract changes, costly simulations, and evidence promotion.

The agent may propose hypotheses, candidate architectures, schedules, and experiments. It may not certify feasibility, invent device parameters, modify frozen requirements, or claim physical performance.

Evaluate whether specialization is warranted only after a representative task set exists. Compare a general model with retrieval/tool grounding, prompt specialization, and (only if justified) fine-tuning. Measure technical correctness, invalid-proposal rate, evidence citation quality, useful search efficiency, and cost. Do not equate a Tian-aware prompt with a newly trained model.

## 10. First executable milestone: one end-to-end interface transaction

Do not begin with a large array optimizer.

Implement one small, deterministic transaction that crosses the declared electronic–photonic boundary in a reference model:

1. accept a typed input operand and a declared parameter/weight state;
2. validate the transaction and operating context;
3. program or select the reference photonic operation;
4. execute the declared KKA/interference reference operation;
5. capture and interpret the output using an explicit detector convention;
6. validate the result against an independent mathematical reference;
7. record latency/energy fields, including explicit `UNKNOWN` values where no measurement exists;
8. return output, status, provenance, and evidence manifest.

The first implementation is a software/reference transaction, not fabricated hardware. It must not be described as a physical end-to-end demonstration. The transaction contract should be designed so a later RTL/PIC implementation can refine it.

The v0.2 reference fixture uses the already frozen `EIS-TIAN-PIC-INTERFACE-001` logical two-input interference convention as a dependency; it does not modify or reinterpret that frozen contract. The fixture uses `A = 1 + 0i`, `B = 0 + 1i`, and the ideal logical reference coupler, yielding `P_S = 1`, `P_M = 1`, and differential output `P_S - P_M = 0`. This is a mathematical/reference fixture, not a recovered physical MMI scattering matrix or a claim about Tian's fabricated port topology.

The transaction schema is `interface-transaction.schema.json`; the known-answer instance is `interface-transaction-known-answer.json`; the executable reference and tests are in `reference/`. The parameter state is explicitly versioned. The known-answer case uses a committed, settled, calibration-satisfied version valid at the computation timestamp. Negative tests must reject reads before commit/settling, outside the validity interval, and when required calibration is not satisfied.

Acceptance:
- schema-valid input and output;
- explicit static/reloadable/runtime-dynamic parameter mode;
- known-answer cases and edge cases;
- deterministic numerical regression;
- invalid transaction rejection;
- complete provenance;
- no unlabelled energy or timing estimates;
- parameter-version read legality enforced by the reference validator;
- independent known-answer result for the frozen logical interference convention;
- unamortized calibration/reconfiguration cost fields and explicit amortization denominator when an amortized result is reported.

## 11. GitHub CI layers

CI is introduced incrementally:

- **C0 — Repository integrity:** formatting, YAML/JSON syntax, schema validation, required metadata.
- **C1 — Graph and interface:** node/port references, tensor dimensions, units, parameter modes, dependency consistency.
- **C2 — Reference transaction:** known-answer equations, typed state transitions, detector convention, invalid-input rejection.
- **C3 — Numerical tests:** deterministic regression, boundary cases, seeded property tests, precision/tolerance reporting.
- **C4 — Lean 4:** pinned Lean/Mathlib toolchain, compilation, theorem checks, axiom audit where appropriate.
- **C5 — Electronic implementation:** RTL lint, simulation, formal properties, synthesis reports; analog/PIC behavior remains an explicit environment contract unless separately modeled.
- **C6 — Authorized physics simulation:** Tidy3D/PhotonForge or other identified tools, with geometry, materials, boundaries, mesh, solver version, and credit authorization.
- **C7 — Physical evidence:** measurement records, calibration, uncertainty, comparison to predictions, and qualification review.

Each gate reports `PASS`, `FAIL`, `BLOCKED`, or `NOT_RUN`. A workflow completing successfully does not imply that every gate ran. Expensive simulations are opt-in, budget-controlled, and tied to a commit and candidate ID.

## 12. Flexcompute boundary

Flexcompute tools may provide device, circuit, electromagnetic, and multiphysics evidence. They do not replace the EIS system evaluator.

EIS supplies the required physical question and acceptance criteria; the simulation flow returns versioned artifacts, response data, and provenance. The Conductor maps those results into system-level constraints. Simulation success is not physical qualification.

## 13. Evidence labels

Use:
- `SOURCE_REPORTED`
- `SOURCE_DERIVED`
- `MEASURED`
- `SIMULATED`
- `FORMALLY_PROVED`
- `NUMERICALLY_TESTED`
- `ASSUMED`
- `UNRESOLVED`

Every value must include units, operating context, source or method, revision, and uncertainty where applicable. A projection is not a measurement; a test is not a proof; a proof of the model is not proof of physical fidelity.

## 14. Freeze criteria

Version 0.2.0 is a review revision and remains a review draft. It must not be treated as frozen until:
1. Tian and CHEETAH source-derived claims are independently checked;
2. the computation graph and electron–photonic interface scope are explicit;
3. dynamic input, weight, and optical-programming semantics are distinguished and parameter-version read rules are testable;
4. baseline normalization, primary-energy conversion, operational CO2e boundary, and calibration amortization are explicit;
5. the first transaction and acceptance criteria are testable;
6. Lean formalization boundaries, units/assumptions/quality/evidence responsibilities, and proof obligations are reviewed;
7. CI gates and expensive-run authorization are explicit;
8. independent LLM/human reviews are reconciled;
9. the EIS human author approves the revised contract.

**Operating principle:** Lower the requirement. Prove the mathematics. Test the implementation. Record the evidence.

**Physical qualification:** Tidy3D explores; the Conductor remembers and governs; physical evidence determines qualification.
