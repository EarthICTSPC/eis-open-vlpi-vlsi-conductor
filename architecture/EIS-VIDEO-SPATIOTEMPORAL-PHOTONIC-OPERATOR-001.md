# EIS-VIDEO-SPATIOTEMPORAL-PHOTONIC-OPERATOR-001

Status: architecture exploration scaffold; no architecture selected  
Date: 2026-12-14  
Tracking: [Issue #116](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/116)

## 1. Purpose and decision boundary

Define the workload and operator requirements for video inference before choosing a photonic organization or encoding it as a Lean contract.

This document is deliberately an exploration scaffold, not a device specification, proof, simulation result, or qualification record. It does not claim that the Tian reference device implements video inference.

The proof repair in [PR #115](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/115) remains independent. Its compile status must not select or validate any architecture described here.

## 2. Workload representation

A flattened token index is insufficient as the primary architecture description because its numerical ordering can change without changing the underlying video.

Use an explicit token identity. A general representation is:

`q = (t, x, y, c, s, p)`

where:
- `t`: frame/time coordinate or temporal segment;
- `x, y`: spatial coordinate or patch position;
- `c`: feature/channel identity;
- `s`: scale or pyramid level, if present;
- `p`: patch/region metadata, if required by the model.

This is a proposed schema, not a claim that every model uses all coordinates. The workload record must define the actual coordinate domains, sequence boundaries, patch construction, stride, padding, frame rate, resolution, feature dimensions, and any temporal sampling.

A stable token identity must survive any internal flattening or permutation. If a flattened index is used for implementation, the mapping between that index and the semantic coordinates must be explicit and invertible over the represented token set.

## 3. Generic interaction operator

Start from a generic operator rather than a block-diagonal assumption:

`Y_q = \sum_{q' \in Q} K(q,q'; \theta, X) X_{q'}`

Here `Q` is the workload's token/feature set; `K` denotes the effective interaction or computation; and `theta` represents any model/programming parameters. The operator may be linear, locally linearized, data-dependent, sparse, shared, or composed from multiple stages. The exact semantics must be taken from the target inference model.

For a strictly linear kernel, state that restriction explicitly and use `K(q,q')` independent of `X`. For nonlinear or content-dependent operators, do not hide the dependence inside a supposedly fixed matrix.

Required workload evidence:
- target model and inference task;
- input video dimensions, frame rate, duration, and sampling policy;
- tokenization/patch/feature mapping;
- operator semantics and which interactions are actually required;
- output quality metric and baseline;
- batch/concurrency and latency constraints.

## 4. Candidate coupling families — hypotheses only

Compare, do not preselect:

1. **Spatial neighborhood coupling:** local interactions over image-plane neighborhoods, with the neighborhood definition tied to patch geometry.
2. **Temporal-window coupling:** interactions across a bounded time window; window length and boundary behavior are workload parameters.
3. **Multiscale coupling:** interactions across patch or pyramid levels, including cross-scale paths.
4. **Sparse/content-dependent coupling:** selected interactions depend on content or intermediate state; include control and reconfiguration costs.
5. **Optical broadcast/shared coupling:** one optical field or resource serves multiple destinations; explicitly account for fan-out, power distribution, interference, and detection.
6. **Hybrid spatiotemporal coupling:** combine local paths with selected long-range, cross-scale, or temporal paths.

A digital partition may be useful as a scheduling or comparison baseline. It is not automatically the photonic topology.

## 5. Physical mapping and co-design questions

For each candidate, document the proposed SOI photonic signal path and its VLSI control/readout interface. Identify where optical computation occurs and where electronic functions remain.

Do not assume:
- contiguous physical blocks from bounded integer labels;
- maximum tokens per block from the current `BlockPartition`;
- that flattened index distance equals physical optical distance;
- that logical sparsity implies low optical cost;
- that broadcast is free;
- that a smaller MZI or smaller layout is necessarily more energy efficient.

The physical mapping must identify candidate devices and paths, routing/fan-out, coupling and detection, control degrees of freedom, calibration, and the electron–photonic interface transactions.

## 6. Cost, error, and quality ledger

For each candidate, use the same accounting boundary and record each item with provenance:

| Quantity | Required definition / evidence |
|---|---|
| Optical insertion loss | Path- and wavelength-specific source or measured value |
| Fan-out / splitting | Distribution topology, power per destination, and measured or modeled penalty |
| Interference / crosstalk | Coupling and isolation assumptions plus detector impact |
| Detector/readout | Responsivity, noise, bandwidth, dynamic range, and readout energy |
| Reconfiguration | Control count, update rate, switching/heater energy, and duty cycle |
| Thermal control | Active stabilization and steady-state energy; do not assume zero |
| E/O conversion | Conversion energy and bandwidth at the actual interface boundary |
| Latency | Optical propagation, conversion, control, buffering, and pipeline latency |
| Area / routing | Device and interconnect area with design-rule assumptions |
| Temporal error | Independent and correlated error model justified by workload and hardware |
| Inference quality | Task-level metric against a named electronic baseline |
| Energy per accepted inference | Include rejected/failed inferences and all required system overheads |

Allowed evidence labels: SOURCE_REPORTED, ASSUMED, DERIVED, FORMALLY_PROVED, SIMULATED, MEASURED, QUALIFIED. Every number must have a source, units, operating point, and uncertainty where available. Unknown remains UNKNOWN; do not fill gaps with estimates presented as facts.

## 7. Comparison protocol

First establish one workload and one electronic baseline. Then compare candidate operator families against the same:
- inference outputs and quality threshold;
- input resolution, frame rate, duration, and batch;
- accepted-inference definition;
- latency and throughput service level;
- energy measurement boundary;
- environmental and operating conditions.

Report a Pareto comparison across task quality/error, energy per accepted inference, latency, area, control complexity, and implementation risk. Do not collapse the decision to TOPS/W or token throughput alone.

A candidate is not preferred until its apparent benefit survives the complete optical, electronic, control, detector, and workload accounting boundary.

## 8. Formalization gate

Only after the workload and physical operator are selected:
1. freeze a versioned operator specification and coordinate mapping;
2. state explicit assumptions and parameter provenance;
3. define the mathematical contract independently of implementation details where possible;
4. add Lean definitions and theorems in a separate PR;
5. add numerical known-answer tests for executable semantics;
6. keep simulation and measured qualification evidence in separate records.

The existing distance-fiber and tiling lemmas may remain useful for a conditional one-dimensional distance-decay model. They do not establish that a video workload has that geometry or that a photonic network should implement it.

## 9. Current decision

**No architecture selected.** The immediate work is to obtain the target video model/workload semantics and source-backed physical parameters, then compare candidate interaction structures. Paid simulation remains gated by source recovery, evidence completeness, and accounting authorization.
