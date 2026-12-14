# EIS-PTV-COMPUTATIONAL-TOPOLOGY-001

**Status:** Architecture research record; hypotheses only; no topology selected.  
**Date:** 2026-12-14  
**Owner/context:** Earth ICT, SPC (EIS), VLPI–VLSI co-design.  
**Branch:** `arch/eis-video-spatiotemporal-photonic-operator-001`  
**Related records:**
- [EIS-TIAN-PHOTONIC-PATENT-LANDSCAPE-001](../knowledge/patents/EIS-TIAN-PHOTONIC-PATENT-LANDSCAPE-001.md)
- [EIS-TIAN-PATENT-EMBODIMENT-PTC-COMPARISON-001](../knowledge/patents/EIS-TIAN-PATENT-EMBODIMENT-PTC-COMPARISON-001.md)
- [EIS-VRT-REDS4-G1-ELECTRONIC-TRACE-001](traces/EIS-VRT-REDS4-G1-ELECTRONIC-TRACE-001.md)
- [EIS-TIAN-VIDEO-OPERAND-DATAFLOW-001](EIS-TIAN-VIDEO-OPERAND-DATAFLOW-001.md)
- [Architecture issue #116](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/116)

## 1. Purpose and decision

This record prevents the computational structure of a published/patented embodiment from being mistaken for a fundamental physical limit on photonic computation—or for a requirement imposed on EIS's provisional Tian PTV (Photonic Tensor Video) exploration.

**Decision:** retain three computational abstractions for investigation:

1. matrix/block operations;
2. tree-structured reductions or temporal aggregation;
3. graph-structured interactions/message passing.

Do not select one from patent wording, a paper illustration, a programming-language array layout, or the shape of the current Lean contract. The selected workload and its exact operations must determine the mathematical abstraction; the mathematical abstraction and physical constraints then inform the implementation mapping.

No photonic topology, modulator, coupling family, optical path count, or paid simulation is authorized by this record.

## 2. Evidence boundary: what the reviewed Tian sources support

### 2.1 CN112232504B — photonic neural network

The patent abstract describes:
- optical modulation that introduces a nonlinear correspondence between real optical amplitude and optical phase;
- a photonic matrix-calculation unit that performs matrix calculation, with matrix multiplication and nonlinear transformation;
- a projection-calculation unit using optical interference to extract the real part of a complex optical amplitude;
- optical reception of the resulting signal.

The detailed description contains matrix-oriented calculation embodiments and discusses multiple possible component implementations. This is disclosure evidence, not proof that every described embodiment was fabricated or that every alternative was used in the 2025 PTC.

**Evidence classification:** `SOURCE_REPORTED` for the patent text; exact embodiment-to-product correspondence must be assessed separately.

Source: https://patents.google.com/patent/CN112232504B/zh

### 2.2 US12530425B2 / CN112232503 family — computing with optical signal

The reviewed US grant and its Chinese/PCT family concern optical matrix calculation using a unitary transmission matrix and optical extraction of a real component. The disclosure is matrix-operation-centric.

This supports a matrix-calculation embodiment in that family. It does not establish that all photonic computation must be matrix/block structured, nor does it independently establish a tree or graph computational embodiment.

Sources:
- https://patents.google.com/patent/US12530425B2/en
- https://patents.google.com/patent/CN112232503B/en
- https://patents.google.com/patent/WO2021248810A1/en

### 2.3 Tian et al., Photonic Transformer Chip (PhotoniX, 2025)

The published PTC is a specific demonstrated photonic implementation. The EIS patent register records its 10×1 prototype and MNIST/ViT demonstration mapping separately from the broader patent disclosures.

Do not generalize the prototype's array dimensions into a universal VLPI limit. Do not equate its optical signal-distribution network with its computational operator. The exact mapping of any VRT tensor operation to PTC-style operands remains unproven.

Source: https://link.springer.com/article/10.1186/s43074-025-00182-7

### 2.4 Bounded conclusion

In the Tian patent and PTC sources reviewed for this record, matrix/matrix-block calculation is the clearly supported computational organization. The cited split-tree structure in the PTC context is a signal-distribution/fan-out network, not evidence of a tree-shaped algorithmic reduction.

This is a bounded literature observation, not an exhaustive statement about every Tian patent, unpublished design, or possible embodiment. No conclusion about legal claim scope or freedom to operate is made here.

## 3. Three structures that must not be conflated

### 3.1 Matrix/block computation

A matrix/block abstraction describes the mathematical operation: for example, a projection, dot-product family, matrix product, or block of pairwise token interactions.

A physical implementation might use a mesh or another network. The algebra does not uniquely specify the geometry, port ordering, fan-out, time/wavelength multiplexing, or readout.

For VRT, the current source-derived G1 trace identifies Q/K/V projections, self-attention scores, two directional mutual-attention score products, softmax, and value aggregation. Those are distinct operations; the presence of matrix products does not prove that a KKA-style interference primitive replaces the entire attention block.

### 3.2 Tree distribution versus tree computation

A tree can be used for optical power distribution, fan-out, fan-in, or routing. That is infrastructure.

A computational tree is different: internal nodes perform defined operations, such as pairwise temporal aggregation or hierarchical reductions, with specified associativity, precision, ordering, and intermediate state.

A physical splitter tree must not be called a computational tree unless its branching/fan-in behavior implements the specified algorithmic operation. Likewise, an algorithmic reduction tree need not be implemented as a literal optical splitter tree.

### 3.3 Graph-structured computation

A graph abstraction represents entities and relationships that need not form a regular rectangular grid or dense matrix. Photonic graph processing has been explored outside the Tian PTC family.

Yan et al. (Science Advances, 2022; DOI 10.1126/sciadv.abn7630) describe an all-optical diffractive graph neural network. Their abstract reports graph node attributes encoded into strip waveguides, transformed by diffractive photonic computing units, and aggregated by optical couplers.

This is evidence that graph-structured photonic processing has been demonstrated as a distinct research approach. It is **not** evidence that Tian's KKA mechanism implements graph message passing, or that the cited DGNN is directly compatible with Tian's SOI/MZI/KKA implementation.

Sources:
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9200271/
- https://pubmed.ncbi.nlm.nih.gov/35704580/
- https://doi.org/10.1126/sciadv.abn7630

## 4. Row-major / column-major: semantic versus physical layout

Row-major and column-major are array-storage conventions. They describe which index varies fastest in a particular memory representation. They do not, by themselves, define the mathematical operation or dictate a photonic layout.

For an EIS implementation, record these as separate layers:

1. **Logical tensor semantics:** named axes and index meanings, e.g. batch, time, spatial position, channel, head, token.
2. **Mathematical operation:** exact operand dimensions, contraction axes, transpose/conjugation, normalization, and output axes.
3. **Electronic storage layout:** strides, contiguous axes, memory format, tiling and buffer ownership.
4. **Electrical/optical interface mapping:** DAC lanes, modulator controls, optical ports, wavelengths, time slots, detector channels and VLSI routing.
5. **Physical PIC topology:** waveguide connections, crossings, couplers, phase shifters, splitters, fan-out/fan-in and readout.

A transpose or layout conversion can preserve mathematical semantics while changing data movement and control scheduling. A physical implementation cannot be described as a mere “transposed mesh” without defining port correspondence, propagation direction, complex conjugation, calibration, and loss/noise consequences.

**Required rule:** no row-major/column-major argument may be used as a substitute for an explicit logical-index-to-physical-port mapping.

## 5. EIS candidate computational abstractions

These are candidate families, not mutually exclusive chip architectures. A future system may compose them.

| Candidate | Abstract operation | Video use-case hypothesis | Key questions |
|---|---|---|---|
| Matrix/block | Dense or tiled projections and pairwise interaction blocks | VRT Q/K score products, projections, value transforms | Which contractions are actually replaceable? What are the operand dimensions, reuse, normalization and readout costs? |
| Tree | Hierarchical pairwise or multiway reduction | Temporal pooling, multi-scale aggregation, hierarchical motion/feature fusion | What is the exact reduction law? Is it associative? What precision/order is required? How do fan-out/fan-in and accumulated error scale? |
| Graph | Sparse or structured neighborhood interactions | Frame/patch relation graph, motion-conditioned neighborhoods, sparse temporal attention | What defines nodes/edges? How are dynamic edge weights represented? What routing/reconfiguration and aggregation costs arise? |

### 5.1 Matrix/block candidate

Start with the actual electronic operation from G1, not a generic “attention matrix.” Preserve:
- Q/K/V provenance and dynamic/static classification;
- self versus mutual attention branches;
- directional score products;
- positional bias and masks;
- softmax/normalization;
- value aggregation;
- output projection and residual dependencies.

A candidate A/B optical schedule is only a proposed operand schedule. It must state the mathematical expression, complex-field encoding, detector observable, normalization, and electronic work remaining outside the optical core.

### 5.2 Tree candidate

A tree hypothesis must specify:
- leaf semantics (frames, patches, channels, or features);
- internal-node operation;
- branching factor and depth;
- whether order matters;
- whether the reduction is associative or only approximately so;
- intermediate precision, buffering, and synchronization;
- physical fan-out/fan-in hypothesis kept distinct from the algorithm.

Do not assume temporal aggregation is a simple sum or average. Derive it from a named model/task and verify quality.

### 5.3 Graph candidate

A graph hypothesis must specify:
- node identity and feature tensor;
- edge definition and direction;
- static versus runtime-varying adjacency;
- edge weights and their source;
- message function and aggregation function;
- update/nonlinearity;
- sparsity and degree distribution;
- how dynamic connectivity is implemented or emulated;
- whether optical coupling is fixed, programmable, or time-multiplexed.

Do not equate a graph's adjacency matrix with a physical PIC coupling matrix without proving the mapping and accounting for programmability, routing, loss and calibration.

## 6. Common evaluation contract

Every candidate must be compared against the same frozen electronic workload and quality target. The comparison must cover the complete system, not just the photonic primitive.

### Workload and quality
- exact model, source commit, checkpoint hash and preprocessing;
- exact input sequence/frame identities and crop/tiling protocol;
- PSNR, SSIM and LPIPS reported separately where applicable;
- output alignment and boundary policy;
- iso-quality tolerance fixed before candidate evaluation;
- task-level quality measured on the full benchmark, not inferred from a single block.

### Performance and energy
- end-to-end latency and throughput;
- electronic host/accelerator compute;
- memory traffic and buffering;
- E/O conversion, laser/source, modulators and phase/control circuits;
- optical propagation, splitting, coupling and tuning;
- photodetectors, BPD/TIA/ADC and O/E conversion;
- calibration, synchronization, thermal control and idle/static power;
- VLSI controller and data movement;
- area, routing, yield/reliability assumptions and reconfiguration cost.

All energy and power measurements require explicit units, measurement boundary, instrument/source, sampling interval and uncertainty. CO₂e calculations are downstream of validated energy and an explicitly sourced grid-intensity/time/location factor.

### Numerical and physical correctness
- operation-level reference equations;
- complex-field and detector conventions;
- numerical error against the electronic operation;
- noise, drift, crosstalk, quantization and finite dynamic range;
- accumulation of error through the model;
- calibration and reproducibility evidence.

## 7. Evidence tags and current status

| Statement / item | Status |
|---|---|
| CN112232504B describes amplitude/phase-coupled modulation, matrix calculation/nonlinear transformation and interference real-part extraction | SOURCE_REPORTED |
| US12530425B2 family describes unitary optical matrix calculation and real-part extraction | SOURCE_REPORTED |
| Tian PTC is a specific 10×1 prototype and MNIST/ViT demonstration | SOURCE_REPORTED |
| PTC split tree is signal distribution rather than the algorithmic temporal reduction | SOURCE_REPORTED / INTERPRETATION |
| DGNN is a separate graph-structured photonic research demonstration | SOURCE_REPORTED |
| Row-major/column-major do not determine mathematical semantics | DERIVED |
| EIS matrix/block, tree and graph candidates | ASSUMED / RESEARCH HYPOTHESES |
| Which candidate is best for VSR4 | UNKNOWN |
| Whether KKA can replace or approximate VRT attention at iso-quality | UNKNOWN |
| Candidate PIC topology, device parameters and physical performance | UNKNOWN |
| EIS photonic advantage in complete-system energy or latency | UNKNOWN |

No item in this record is `SIMULATED`, `MEASURED`, or `QUALIFIED` evidence of an EIS device.

## 8. Required next sequence

1. **Close G1 electronically:** run the existing CUDA capture harness on the pinned VRT source, checkpoint and REDS4 sample; retain hashes, exact tensors/statistics, environment and benchmark results. Current G1 source trace is complete; runtime capture and full REDS4 baseline remain pending.
2. **Derive G2 from measured operator data:** identify candidate dynamic operand pairs, exact contraction axes, data reuse, normalization and buffers. Keep candidate schedules provisional.
3. **Only then compare computational abstractions:** determine whether a tree or graph formulation is actually supported by the VSR workload and can preserve the same task semantics/quality. Do not invent a tree/graph reformulation merely to escape matrix blocks.
4. **Create iso-quality, complete-system ledger:** compare each viable candidate with the electronic VRT baseline under a predeclared quality tolerance and identical workload.
5. **Gate any physical experiment:** recover exact source/PDK/device inputs, establish accounting and budget, and authorize the smallest discriminating experiment. No paid Tidy3D/FlexCompute job is authorized by this record.
6. **Formalize only after selection:** Lean should encode a selected mathematical contract and its explicit assumptions; the current proof-repair PR remains separate.

## 9. Non-goals and guardrails

- No assertion that Tian's PTC already performs video inference.
- No assertion that every Tian patent embodiment is matrix-only; this record is bounded to reviewed disclosures.
- No assertion that optical computation is inherently limited to matrices.
- No assertion that a splitter tree is a computational tree.
- No assertion that a DGNN uses Tian's KKA mechanism.
- No fixed A/B semantic assignment.
- No six-video-frames-to-six-optical-paths mapping.
- No inference that array storage order determines PIC geometry.
- No photonic superiority, iso-quality, energy or latency claim without measured complete-system evidence.
- No changes to PR #115 or its Lean contract.

**Governing principle:** choose the computation from the workload; choose the physical mapping from the computation and device constraints; qualify only from reproducible evidence.
