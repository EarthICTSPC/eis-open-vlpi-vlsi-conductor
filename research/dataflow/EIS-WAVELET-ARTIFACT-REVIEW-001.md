# EIS-WAVELET-ARTIFACT-REVIEW-001

**Status:** Source-level artifact inspection complete; EIS protocol implementation not yet started.  
**Date:** 2026-12-14  
**Workstream:** Issue #117 — Dataflow semantics and compiler lowering

## 1. Source inspected

Repository: https://github.com/plum-umd/wavelet  
Branch inspected: `main`  
Lean project: `wavelet-core/lean`  
Pinned toolchain in inspected tree: `leanprover/lean4:v4.24.0`  
Lake project imports Mathlib from Git; `Thm` is a separate Lean library target. The repository README's verification path is `cd wavelet-core/lean && lake exec cache get && lake build Thm`.

Inspected source files:
- `Wavelet/Dataflow/AsyncOp.lean`
- `Wavelet/Dataflow/Proc.lean`
- `Wavelet/Semantics/Lts.lean`
- `Wavelet/Thm/Dataflow/AltStep.lean`
- `Wavelet/Thm/Dataflow/IndexedStep.lean`
- `Wavelet/Thm/Compile/Fn/Simulation.lean`
- `Wavelet/Thm/Determinacy/Determinism.lean`

This was a source inspection, not a local build or independent reproduction of Wavelet.

## 2. What Wavelet actually models

### 2.1 Dataflow state and transition relation

`Wavelet/Dataflow/Proc.lean` defines:
- `AtomicProc`: synchronous operators and asynchronous operators;
- `Proc`: input/output channel vectors plus a list of atomic processes;
- `Config`: process plus `ChanMap` channel state;
- `Config.Step`: labelled operational transitions.

The transition constructors include:
- initial input injection;
- output extraction;
- synchronous operator firing after required input values are available;
- asynchronous operator firing, which updates the operator's local state and channel contents.

The asynchronous firing constructor explicitly requires a successful channel pop and then pushes the selected output values. This is a useful semantic pattern for EIS: a firing is a state transition with explicit consumption and production, not a prose-level statement that two components communicate.

### 2.2 Asynchronous operator semantics

`Wavelet/Dataflow/AsyncOp.lean` defines operators including switch, steer, merge, forward, fork, order, const, forward-with-constants, sink, invariant and inactive operators.

The file explicitly distinguishes asynchronous operators by their ability to choose which input channels to read based on state and which output channels to write based on input values. Its `Interp` relation records:
- all available input/output channels;
- the subset actually consumed/produced;
- input/output values;
- next operator state.

Two particularly relevant theorems are:
- `AsyncOp.Interp.det_inputs`: for a given async operator state and available channel sets, the selected input channels are deterministic;
- `AsyncOp.Interp.det_outputs`: when the input values are the same, selected inputs, outputs, output values and next operator state are deterministic.

These results are operator-local. They do not by themselves prove global determinacy of an arbitrary EIS interface or physical system.

### 2.3 Explicit operator scheduling

`Wavelet/Thm/Dataflow/IndexedStep.lean` introduces `Config.IndexedStep`, which records the index of the atomic process that fires. It proves equivalence between indexed and unindexed steps for yield/silent transitions, and uniqueness properties for a given process index under determinacy assumptions.

This is a useful model for EIS's scheduler: retain operation identity and firing identity explicitly rather than treating an arbitrary arrival or execution order as semantic identity.

### 2.4 Compiler correctness

`Wavelet/Thm/Compile/Fn/Simulation.lean` states `sim_compile_fn`, a forward-simulation theorem connecting the sequential source-function semantics to the compiled dataflow process semantics. Its explicit precondition includes `fn.AffineVar`; the theorem is not an unconditional equivalence between arbitrary sequential programs and arbitrary dataflow graphs.

This is the right general pattern for a later EIS lowering proof: specify a source workload semantics, specify a target execution semantics, define a simulation/refinement relation, and prove that each source step is represented by target execution under the stated well-formedness conditions.

### 2.5 Determinacy and deadlock boundary

The inspected Wavelet source contains substantial indexed-step and determinacy machinery. Its dataflow channel map and operational semantics are not, by themselves, an EIS proof for bounded hardware FIFOs, VLPI readiness, detector epochs, CDC, analog timing, or fault recovery.

Do not transfer the paper's deadlock-freedom headline into an EIS claim without tracing the exact theorem statement, assumptions, and proof dependencies in the artifact and paper. This inspection did not independently establish that theorem's full scope.

## 3. EIS design implications

Reuse the *shape* of Wavelet's formal approach, not its complete language or operator library:

1. Define EIS token identity and protocol state.
2. Define a labelled transition relation with explicit queue consumption and production.
3. Make asynchronous scheduling choices explicit.
4. Prove local transition invariants first.
5. Only then prove trace properties and compiler/lowering simulation.

EIS must add protocol state that is outside Wavelet's current abstraction:
- two distinct dynamic operand streams A and B;
- matching key for the operation/activation/window/patch;
- finite queue capacities;
- an in-flight operation identity;
- VLPI configuration/calibration epoch;
- readout validity and output identity;
- reset/fault/cancellation semantics.

The payload and optical computation should remain abstract at this stage.

## 4. First theorem: accepted-pair identity

Define a token key containing the identity fields required by the workload contract. The initial version should use a small explicit key, for example:

`OperationKey := { workloadId, activationId, operationId, configEpoch }`

The exact fields should be frozen before coding; do not invent frame/head/patch coordinates that the selected workload does not require. The token payload is abstract and is not part of the matching rule unless the workload contract says otherwise.

Define an `acceptPair` transition that:
- requires both A and B queues to be nonempty;
- requires the head token keys to be equal;
- consumes exactly those two head tokens;
- creates one in-flight operation carrying that same key;
- is disabled while another operation occupies a single-issue VLPI, unless the selected interface explicitly supports multiple in-flight operations.

First theorem target:

**Pair acceptance preserves identity.** Every accepted in-flight pair has equal A/B keys, and the in-flight operation key equals that common key.

This should be a direct consequence of the transition constructor's guard, not a theorem that relies on queue arrival order.

## 5. Minimal proof order

### M0 — definitions and executable transition model
- typed `OperationKey`;
- distinct A/B token types or a token type with a statically distinguished operand role;
- finite queue state and capacities;
- optional in-flight operation;
- readout/output state;
- initial state and legal transition relation.

### M1 — first safety proofs
1. **Pair identity:** accepted A and B keys are equal and the in-flight key is preserved.
2. **No overflow:** every enqueue transition preserves queue length `≤ capacity`.
3. **No underflow:** every dequeue/accept transition requires a nonempty queue and consumes exactly the head.
4. **No silent duplication/loss:** define a token-accounting relation across queued, in-flight and completed states; prove each transition preserves the accounting ledger.
5. **Readout identity:** a completion/readout can be accepted only for the currently outstanding operation and matching configuration epoch.

The pair-identity theorem should be the first green theorem. Overflow/underflow should follow immediately. Token conservation is next because it requires a carefully defined accounting model. Readout identity follows after the completion and epoch state is represented.

### M2 — schedule and trace properties
Prove determinacy only after defining permitted reordering and concurrency. Do not require all internal transition interleavings to be identical; require equality of the externally observable trace modulo explicitly permitted independent-operation reordering.

### M3 — conditional liveness
State fairness assumptions explicitly. A VLPI that never completes or a consumer that never accepts output can prevent progress; no unconditional progress theorem is appropriate under such an environment.

### M4 — refinement
Relate the abstract protocol to a concrete VLSI controller/RTL handshake only after the protocol is stable. Keep analog/optical operation completion abstract until separately justified.

## 6. Recommended implementation boundary

Create a standalone Lean project under `research/dataflow/lean/`, separate from:
- PR #115 and its Tian compile repair;
- the existing `EIS-TIAN-END-TO-END-COMPILE-001` project;
- the VRT/CUDA G1 runtime-capture workstream.

Use a pinned toolchain and a separate CI job. Start with a small dependency footprint. Do not import Tian's complex-number photonic model into the protocol proof.

The first commit should contain the protocol definitions and the pair-identity theorem only. Add finite-capacity and token-accounting proofs in subsequent small commits after the first model compiles. This makes proof failures attributable and keeps the first acceptance boundary narrow.

## 7. Non-claims

This work proves properties of an abstract protocol model only. It does not prove:
- optical transfer-function correctness;
- detector bandwidth, noise or dynamic range;
- analog metastability or clock-domain crossing correctness;
- real-world deadlock freedom without stated fairness/resource assumptions;
- latency, throughput, energy or CO₂e;
- a particular PIC topology or physical port mapping.

No topology is selected and no paid simulation is authorized by this artifact.
