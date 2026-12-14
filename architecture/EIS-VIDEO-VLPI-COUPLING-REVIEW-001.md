# EIS-VIDEO-VLPI-COUPLING-REVIEW-001

**Status:** Candidate-family review; no architecture selected.  
**Track:** B — Issue #116  
**Branch:** `arch/eis-video-spatiotemporal-photonic-operator-001`

## 1. Purpose

Turn the initial six-family brainstorming into a workload-first comparison framework. The families are hypotheses that may be combined, not six mutually exclusive chip architectures. This document does not select a winner, define a fabricated device, or authorize paid simulation.

## 2. Coordinate discipline: semantics before implementation

Use two separate coordinate spaces.

### Workload-semantic coordinates

`q = (t,x,y,c,s,p_{\text{patch}})`

- `t`: frame, temporal step, or sequence position;
- `x,y`: spatial position in a declared coordinate system;
- `c`: feature/channel identity;
- `s`: scale or pyramid level;
- `p_patch`: patch/window identity or patch-local position, if the model requires it.

These fields describe the model's data and relationships. Their exact meaning and units must be fixed by the selected workload. A patch identifier should not be conflated with a photonic path.

### Implementation-mapping coordinates

A proposed implementation may introduce a separate mapping such as `m(q) -> (port, wavelength, waveguide, time slot, detector, electronic lane)`. These are implementation choices, not intrinsic properties of a video token.

**Important correction:** Gemini's original `p` described photonic/multiplexing path or port. That is useful in a hardware mapping, but it should not be part of the semantic token identity by default. Keep it separate to avoid making the workload depend on a proposed chip topology.

## 3. General interaction abstraction and its limits

A useful first abstraction is:

[
Y_q = sum_{q' in Q} K(q,q';	heta,X) X_{q'}.
]

This represents an interaction or weighted-aggregation stage. It is not a universal model of all video inference. A selected reference model may also require nonlinear activation, normalization, attention/softmax, recurrent state, quantization, memory movement, data-dependent control, or other operations. The workload specification must identify which operations this abstraction covers and which remain outside it.

The support of `K` is a design hypothesis until derived from the reference model. Any approximation must be evaluated against task-level quality, not only matrix error.

## 4. Six candidate coupling families

| ID | Candidate family | Workload hypothesis | Potential photonic role | Main costs and risks |
|---|---|---|---|---|
| F1 | Local spatiotemporal window | Outputs depend primarily on bounded spatial neighborhoods and bounded temporal lags | Structured local linear transforms; limited-reach optical coupling | Long-range dependencies omitted; boundary handling; motion/occlusion; routing overhead |
| F2 | Multiscale hierarchical coupling | Fine local features combine with coarser spatial/temporal context | Parallel transforms across scales; selected coarse broadcast | Scale conversion, synchronization, inter-scale alignment, buffering and latency |
| F3 | Optical broadcast/shared resources | Many destinations consume shared signals or common transforms | Splitters, shared interferometric resources, wavelength/time multiplexing where justified | Fan-out and insertion loss, detector SNR/dynamic range, crosstalk, calibration and thermal drift |
| F4 | Content-dependent sparse coupling | Only a subset of possible interactions is useful for a given input | Selective optical activation or hybrid routing | Saliency/selection cost, switching energy, control latency, irregularity, workload-dependent sparsity |
| F5 | Temporal delay-line/recurrent coupling | Streaming outputs depend on prior frames or recurrent state | Optical/electronic delay paths or recurrent state transfer | Delay dispersion, storage/buffering, synchronization, accumulated error, control and reset behavior |
| F6 | Hybrid photonic-electronic residual | Some dense/linear operations suit optics while precision-sensitive or irregular residual work remains electronic | Photonic acceleration of selected kernels with electronic residual/control path | E/O and O/E conversion, ADC/DAC, memory traffic, interface latency, precision and calibration |

These families are composable. A candidate may, for example, use F1 for local interactions, F2 for coarse context, and F6 for residual computation. F3 is a resource-sharing strategy that may appear inside several families rather than a complete workload operator on its own.

## 5. Shared cost, error, and provenance ledger

Every candidate must use the same system boundary and ledger fields.

| Ledger field | Required definition | Evidence label |
|---|---|---|
| Active support of K | Exact permitted input/output interactions and any data-dependent selection rule | ASSUMED / DERIVED |
| Task fidelity | Benchmark metric and quality loss against the electronic reference | SOURCE_REPORTED / SIMULATED / MEASURED |
| Optical path loss | Propagation, splitter, crossing, coupling, and fan-out losses with wavelength and geometry | SOURCE_REPORTED / DERIVED / SIMULATED / MEASURED |
| Noise and effective resolution | Shot noise, RIN, phase/thermal noise, detector/TIA/ADC limits, crosstalk; state the ENOB method | SOURCE_REPORTED / DERIVED / SIMULATED / MEASURED |
| Temporal error | Per-frame and sequence-level error, drift, state retention, synchronization and error accumulation | ASSUMED / DERIVED / FORMALLY_PROVED / SIMULATED / MEASURED |
| Reconfiguration and thermal energy | Static bias power, tuning energy, switching frequency, settling time and thermal stabilization | SOURCE_REPORTED / DERIVED / SIMULATED / MEASURED |
| E/O and O/E | Modulator/driver, laser, detector/TIA, ADC/DAC energy and latency | SOURCE_REPORTED / DERIVED / SIMULATED / MEASURED |
| Memory and data movement | Bytes moved, memory hierarchy, buffering, bandwidth, and energy per transfer | SOURCE_REPORTED / DERIVED / SIMULATED / MEASURED |
| VLSI and packaging | Driver/control area, routing, thermal isolation, packaging, process and interface constraints | SOURCE_REPORTED / ASSUMED / SIMULATED / MEASURED |
| End-to-end energy | Include compute, optical source, conversion, control, memory, tuning, and required host work under a declared boundary | DERIVED / SIMULATED / MEASURED |
| Latency and throughput | Include preprocessing, transfer, optical settling, readout, postprocessing and queueing | DERIVED / SIMULATED / MEASURED |
| Operational CO2e | Explicit geography, grid factor, time period, energy boundary and unit conversion | SOURCE_REPORTED / DERIVED / MEASURED |

EIS canonical evidence labels are: `SOURCE_REPORTED`, `ASSUMED`, `DERIVED`, `FORMALLY_PROVED`, `SIMULATED`, `MEASURED`, and `QUALIFIED`. Terms such as `paper-derived` and `open` may be used informally in notes but should map to a canonical label (`SOURCE_REPORTED` or `UNKNOWN`).

A proof can establish a mathematical property of a declared model; it cannot establish physical loss, ENOB, measured energy, or qualification. A solver result remains SIMULATED until validated by measurement.

## 6. Workload-selection decision: choose the task before the architecture

The first standards-facing anchor should be a task with:
1. a public, reproducible dataset or benchmark;
2. a named reference model or a sufficiently precise baseline;
3. accepted task-quality metrics;
4. defined input/output semantics and temporal context;
5. measurable latency, throughput, and operating conditions;
6. a credible electronic baseline and public evaluation procedure;
7. a computation graph that can be decomposed into operations and data movement.

Candidate task families to investigate include video enhancement/restoration, frame interpolation, video understanding/recognition, and video generation. Do not rank them based on presumed photonic suitability before checking benchmark maturity, model structure, and complete-system costs.

A standards document may define bitstream, codec, transport, or conformance behavior; it is not automatically an inference benchmark. Identify the relevant standards body and distinguish normative standard requirements from research benchmark protocols.

## 7. Gemini assignment: independent adversarial review and task recommendation

Ask Gemini to act as an independent reviewer, not as an architecture salesperson. Require it to:

1. Audit the semantic/implementation coordinate separation. Identify ambiguities, missing indices, and cases where a model's actual representation differs from `(t,x,y,c,s,p_patch)`.
2. Review F1–F6 for overlap, omissions, incorrect physical assumptions, and non-composable categories. Identify any additional family only if it represents a materially distinct workload interaction.
3. For each task family (enhancement/restoration, interpolation, understanding/recognition, generation), identify at least two credible public benchmarks or standards-adjacent evaluation resources, named reference models where available, task metrics, temporal context, and public evaluation access.
4. Compare task families against the seven workload-selection criteria in Section 6. Provide a transparent weighted or ordinal assessment, explain the weights, and show sensitivity to reasonable changes. Do not use photonic advantage as an input to the task choice.
5. For each task family, describe which of F1–F6 may be relevant and what evidence would be needed to establish that relevance. Distinguish model facts from architecture hypotheses.
6. Build a source-backed evidence table. Provide working source URLs, publication/document dates, and exact claims supported. Mark unverified figures UNKNOWN. Do not invent optical parameters, chip dimensions, energy numbers, or Tian video capability.
7. Propose one primary anchor workload and one fallback, with reasons and unresolved questions. If evidence does not justify a single winner, say so.

**Required response format**
- Executive recommendation (with confidence and caveats);
- task-selection comparison table;
- benchmark/model/metric/source table;
- F1–F6 relevance matrix per task;
- coordinate/operator critique;
- missing evidence and follow-up questions;
- a revised standards-facing one-page narrative outline.

**Explicit prohibitions**
- Do not select an optical architecture or claim photonic advantage.
- Do not present literature projections as measured EIS results.
- Do not conflate video codec/transport standards with video-inference task benchmarks.
- Do not assume `p` is a semantic token coordinate if it is actually a physical port.
- Do not write Lean theorems or change repository code.
- Do not treat a weighted score as objective truth; expose assumptions and sensitivity.

## 8. EIS decision gate after Gemini review

Gemini's response is advisory input. EIS will verify sources, resolve workload definitions, and make the decision. The gate is:

1. Validate source links and benchmark accessibility.
2. Freeze a task/model/dataset/metric/baseline tuple.
3. Derive the model's actual spatiotemporal interaction structure.
4. Populate the shared F1–F6 cost/error ledger with UNKNOWN where data is absent.
5. Compare candidate compositions under the same end-to-end system boundary.
6. Only then define architecture-specific Lean contracts and decide whether targeted simulation is justified.

**Current decision:** no task selected, no architecture selected, no paid simulation authorized.
