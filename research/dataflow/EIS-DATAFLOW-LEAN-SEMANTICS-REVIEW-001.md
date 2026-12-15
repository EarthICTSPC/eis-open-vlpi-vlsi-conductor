# EIS-DATAFLOW-LEAN-SEMANTICS-REVIEW-001

**Status:** Research review and proposed first formal milestone  
**Date:** 2026-12-14  
**Workstream:** Issue #117 — Dataflow semantics and compiler lowering

## 1. Finding: Lean 4 has a directly relevant precedent

The most directly relevant result found is:

Zhengyao Lin, Yi Cai, and Milijana Surbatovich, “Let It Flow: A Formally Verified Compilation Framework for Asynchronous Dataflow,” *Proceedings of the ACM on Programming Languages*, 10(PLDI), Article 185, June 2026. DOI: 10.1145/3808263.

- Paper: https://doi.org/10.1145/3808263
- Open paper PDF: https://zhengyao.page/papers/wavelet.pdf
- Source: https://github.com/plum-umd/wavelet
- Artifact: https://zenodo.org/records/19393250
- Lean formalization: `wavelet-core/lean`
- Repository verification instructions: `cd wavelet-core/lean && lake exec cache get && lake build Thm`

Wavelet formalizes and verifies core compiler passes from an elaborated sequential language to an asynchronous dataflow calculus. The paper reports proofs of forward simulation, determinacy, and deadlock-freedom for the modeled compiler passes. It combines a frontend capability/fence discipline with Lean-verified control-flow conversion and graph linking.

Important boundary: Wavelet is a compiler-verification precedent for spatial asynchronous dataflow. It is not an EIS photonic interface model, not a proof of optical device behavior, and not proof that arbitrary finite-buffer VLPI–VLSI implementations are deadlock-free. The exact assumptions and proof scope must be extracted from the artifact and paper before reuse.

## 2. Other relevant Lean 4 precedents

### Veil — transition-system verification

George Pîrlea et al., “Veil: A Framework for Automated and Interactive Verification of Transition Systems,” CAV 2025.

- Paper: https://doi.org/10.1007/978-3-031-98682-6_2
- Lean 4 framework for specifying concurrent/distributed transition systems, safety invariants, and bounded traces, with automated and interactive proof modes.

Relevance: a useful pattern for modeling the interface as a labelled transition system with state, actions, invariants and trace properties. It is not specifically a photonic/dataflow model.

### Sparkle — hardware verification in Lean 4

- Repository: https://github.com/Verilean/sparkle
- Verification guide: https://github.com/Verilean/sparkle/blob/main/docs/reference/Verification_Framework.md

The project documents pure state-machine specifications, safety/liveness/fairness proofs, and optional refinement to a synthesizable Signal DSL. It gives examples of mutual exclusion, bounded waiting, work conservation, FIFO capacity patterns and refinement.

Relevance: possible later implementation/refinement route for synchronous electronic control logic. Do not assume it models asynchronous optical propagation or analog behavior.

### circuitlib / FormalHDL

- circuitlib: https://github.com/matthunz/circuitlib
- FormalHDL: https://github.com/frieszadam/formal-hdl

These are smaller Lean 4 hardware/circuit modeling efforts. They are useful for exploration of circuit data types, sequential state and functional correctness, but are not the primary semantic precedent for EIS asynchronous dataflow.

### Related non-Lean formalization

“Nondeterministic Asynchronous Dataflow in Isabelle/HOL,” ITP 2025, DOI 10.4230/LIPIcs.ITP.2025.30, formalizes asynchronous networks with sequential/parallel composition and feedback using coinduction and weak bisimilarity.

- https://doi.org/10.4230/LIPIcs.ITP.2025.30

This is not a Lean 4 example, but it is a useful reference for the mathematical semantics of nondeterministic asynchronous networks.

## 3. Recommended EIS formalization boundary

Model the electronic–photonic interface first as an abstract protocol, not as a detailed optical simulator.

A candidate state includes:

- input queues for operand streams A and B;
- token identity: workload, frame/window, head/patch or other named activation coordinates;
- sequence/order and validity metadata;
- finite buffer capacities and occupancy;
- handshake state and backpressure;
- electronic scheduler/control state;
- VLPI readiness, configuration/calibration epoch and busy/available state;
- accepted input pair and in-flight operation identity;
- readout/detector-valid state and output queue;
- reset, fault and cancellation state.

A candidate transition relation includes:

- enqueue A / enqueue B;
- accept a matched operand pair;
- issue/configure an optical operation;
- complete optical operation (abstract event, not a physical timing model);
- accept detector/readout result;
- enqueue output;
- consume output;
- stall on unavailable input/output capacity;
- reset or fault transition.

Do not assume A and B are paired by arrival order unless the workload contract explicitly requires that. Prefer explicit matching keys and prove that unmatched tokens cannot be accidentally combined.

## 4. Candidate first Lean milestone

Create a small independent Lean project or module under the dataflow research branch. Do not edit the existing Lean repair PR #115 or merge this work into the Tian compile experiment.

### M0 — protocol types and transition system

Define:
- typed token identity and payload abstraction;
- protocol state;
- finite-capacity queue model;
- legal transition relation;
- initial-state predicate;
- reachable-state predicate or finite trace semantics.

Keep the payload abstract initially. A token may carry a symbolic value; no complex-number or photonic physics dependency is required for protocol proofs.

### M1 — safety properties

Prove:
1. no enqueue beyond declared capacity;
2. no dequeue from empty queue;
3. accepted tokens are neither lost nor duplicated in the abstract accounting model;
4. operand pairing uses equal matching keys;
5. no output is attributed to the wrong input pair/activation;
6. reset/fault behavior is explicit and cannot silently produce a valid result;
7. readout is accepted only for an outstanding operation with matching identity/configuration epoch.

### M2 — ordering and determinacy

Define the allowed schedule nondeterminism. Prove that any two legal executions under the stated assumptions produce the same ordered observable output trace, or state precisely where reordering is permitted.

This is the EIS analogue of the determinacy concern addressed by Wavelet.

### M3 — liveness under explicit fairness assumptions

State fairness assumptions explicitly (e.g., a ready optical unit eventually completes, a continuously offered output is eventually consumed, arbitration is fair). Prove conditional progress. Do not claim unconditional deadlock freedom if the environment can stall forever.

### M4 — refinement boundary

Only after the abstract protocol is stable, define a refinement relation to a concrete electronic controller or RTL-level handshake implementation. A later optical model can refine the abstract operation-completion event with separately justified timing/error behavior.

## 5. Asynchronous protocol details that must not be hidden

- Distinguish valid/ready handshake semantics from four-phase request/acknowledge or other asynchronous protocols.
- Do not impose a global clock unless the selected implementation has one.
- If electronic and photonic subsystems use different clock/timing domains, model synchronization/CDC obligations separately.
- A bounded FIFO and an unbounded mathematical channel are different models.
- Liveness requires environmental fairness/progress assumptions.
- Backpressure can propagate across the VLPI–VLSI boundary; buffer sizing and deadlock analysis must include the entire dependency cycle.
- Optical completion is initially an abstract event. Lean protocol proofs do not establish propagation delay, detector bandwidth, thermal drift, loss, noise or energy.

## 6. EIS relationship to Wavelet

Study Wavelet before implementing M0. Specifically recover:
1. the Lean definitions of the source and target languages;
2. the dataflow channel and operator semantics;
3. the forward-simulation theorem statements and assumptions;
4. the determinacy theorem and how capability/fence soundness is carried through;
5. the deadlock-freedom statement and whether it is semantic or depends on progress assumptions;
6. the graph linking proof and treatment of loops/feedback;
7. the exact `lake build Thm` reproducibility requirements and toolchain.

Do not copy Wavelet wholesale. EIS's first formal target is a heterogeneous interface protocol with explicit pairing, finite buffers, configuration epochs, detector validity and fault/reset behavior.

## 7. Proposed first artifact

`EIS-ASYNC-VLPI-VLSI-INTERFACE-001`

A small Lean 4 protocol model, compiled and proved in its own CI job. First known-answer proofs should cover matching-key correctness, no overflow/underflow, conservation of accepted operand tokens, and readout identity. The initial model should use abstract payloads and finite bounded queues.

Acceptance requires:
- pinned Lean toolchain and dependencies;
- clean `lake build`;
- no `sorry`, `admit` or added axioms;
- theorem statements reviewed before implementation;
- machine-readable test/CI evidence and reproducible source commit;
- no changes to PR #115.

## 8. What Lean proves — and what it does not

Lean can prove that the mathematical protocol model obeys its stated invariants and that a concrete implementation refines that model, if the refinement proof is supplied.

Lean alone does not establish that:
- an optical component physically implements the abstract operator;
- a detector has the modeled bandwidth or noise;
- a real asynchronous circuit meets analog metastability constraints;
- a simulation matches fabrication;
- a system meets energy, latency or quality targets.

Those require circuit-level analysis, CDC/analog verification, simulation and ultimately measured physical evidence.

## 9. Research conclusion

Yes: EIS can model asynchronous electronic–photonic dataflow interfaces in Lean 4. Wavelet demonstrates that Lean 4 can support formal verification of asynchronous dataflow compiler semantics. Veil and Sparkle offer complementary transition-system and hardware-verification patterns.

The appropriate EIS strategy is to reuse the semantic and proof architecture of these projects, then formalize the EIS-specific VLPI–VLSI boundary. Start with token identity, matching, bounded buffering, handshakes, readout identity and conditional progress. Do not begin with optical physics or a complete VRT graph.
