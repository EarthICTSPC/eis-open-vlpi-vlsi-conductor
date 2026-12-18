# EIS-VIDEO-PROBLEM-SPECIFICATION-001

**Status:** DRAFT / APPLICATION-FIRST / ARCHITECTURE-NEUTRAL  
**Version:** 0.1.0  
**Owner:** Earth ICT, SPC  
**Authority:** Research specification; not a benchmark result, device specification, or product commitment

## 1. Purpose

Define the video problem EIS intends to solve before selecting an attention architecture, mapping to Tian's photonic transformer chip (PTC), or choosing a photonic embodiment.

> What useful video transformation must the system perform, on what input stream and operating domain, to what spatial and temporal quality, at what service rate and latency, under what complete-system energy and memory constraints?

The application problem is primary. VRT, REDS4, transformer attention, matrix multiplication, and SoftMax are not definitions of the EIS video problem. They are possible reference implementations, datasets, or algorithmic choices requiring independent justification.

## 2. Problem statement

Given an input video sequence X=(x₀,…,xₜ₋₁) and explicit task configuration c, produce Y=F(X;c)=(y₀,…,yₜ'₋₁) satisfying a declared application contract.

The task family may include restoration/enhancement (denoising, deblurring, super-resolution), frame-rate or temporal reconstruction, space-time resolution transformation, and other video service functions justified by evidence. Each workload instance selects one task and freezes its own evaluation protocol. These task families are not interchangeable.

## 3. Required application contract

Every instantiated workload records:

| Dimension | Required specification |
|---|---|
| Input identity | Source, provenance, rights, hash, split, preprocessing |
| Input stream | Width, height, color representation, bit depth, frame count/rate, timestamps, missing/corrupt-frame policy |
| Output stream | Dimensions, color representation, bit depth, frame count/rate, timestamp and alignment semantics |
| Task semantics | Restoration/transformation objective; allowed changes and invariants |
| Quality | Spatial fidelity, perceptual quality, temporal consistency, task-specific metrics and thresholds |
| Service mode | Offline/batch, interactive, live/streaming, or archival; one primary profile per instance |
| Service level | Accepted useful output rate, completion deadline/latency distribution, concurrency, duty cycle |
| Memory | Input/output buffering, temporal context, working-set capacity, bandwidth, allocation policy |
| Energy | Explicit source-to-output boundary, measurement method, uncertainty, energy per accepted useful output |
| Reliability | Failure/retry behavior, dropped-frame policy, availability and recovery |
| Evidence | Immutable model/config/data identities, methods, artifacts, hashes, provenance class |

Unknown values remain UNKNOWN or UNRESOLVED; they are not zero and are not inferred from a diagnostic crop.

## 4. Quality is multi-dimensional

Acceptance keeps separate predicates for spatial fidelity (e.g. PSNR/SSIM), perceptual quality (e.g. LPIPS), temporal consistency (flicker, motion coherence, temporal warping error or an appropriate alternative), and task-specific correctness/alignment.

No metric compensates for failure of another mandatory metric through a weighted average. Freeze reference alignment, color space, crop/border policy, aggregation, implementation version and thresholds.

## 5. Service profiles

- **Offline/batch:** throughput and completion time may dominate; no hard per-frame deadline is presumed.
- **Interactive:** end-to-end/tail latency, responsiveness and sustained quality matter.
- **Live/streaming:** frame deadlines, jitter, buffering, dropped-frame policy, temporal context and sustained throughput are mandatory.

These are alternatives, not approved requirements. A service owner must select one before numeric thresholds are assigned.

## 6. Algorithm and architecture neutrality

The workload contract does not require VRT, transformer attention, Q/K/V decomposition, matrix multiplication, SoftMax or its omission, Tian's 10×1 prototype, 11 MZIs, a fixed port/pad count, or an MZI-only implementation.

An electronic baseline is useful evidence, but it is not the normative definition of the task. Candidate algorithms are compared using identical input/output contracts, quality criteria and service requirements.

## 7. Operand and dataflow characterization

For each candidate algorithm, describe an explicit typed dataflow graph. Classify each value independently as DYNAMIC_INPUT, STATIC_PARAMETER, DYNAMIC_PARAMETER, DYNAMIC_CONTROL, DERIVED_INTERMEDIATE, STATEFUL_CONTEXT or UNKNOWN.

Record shape, precision, update cadence, producer, consumers, lifetime, residency and transfer boundaries. Do not assume model intermediates correspond to optical operands. Do not equate logical tensor reads with physical memory transfers.

## 8. Photonic exploration question

Only after application and algorithm contracts are defined should EIS ask:

> Which mathematical suboperations can be implemented by a Tian-inspired coherent-interference/KKA family, with what operand encoding, optical transfer function, readout, numerical error, control cadence, and complete-system cost?

Explore direct coherent pairwise interference, multi-field interference and weighted superposition, programmable phase/amplitude transformations, tiled or sparse structures, hybrid partitions, and alternative physical realizations of the same declared operator.

No candidate is presumed equivalent to conventional attention. No matrix-multiply-plus-SoftMax graph is presumed to be the correct target. Conversely, no SoftMax-free candidate is presumed to solve the application.

## 9. Evidence and acceptance gates

Evidence labels: SOURCE_REPORTED, DERIVED, SIMULATED, MEASURED, REPRODUCED, ASSUMED, UNKNOWN.

- G0 Problem freeze: task semantics, I/O, quality and service mode specified.
- G1 Workload identity: rights-cleared immutable data/model/config/evaluation identity.
- G2 Algorithm characterization: independent operation graph, operand schedule, memory/data movement and reference baseline.
- G3 Candidate operator: exact function, interface, error budget, update cadence and hybrid fallback.
- G4 Formal contract: Lean specification of selected abstract semantics and properties; assumptions explicit.
- G5 Comparative evidence: same inputs and acceptance contract; quality, latency, memory, energy and uncertainty measured or unresolved.
- G6 Physical qualification: separate embodiment/metrology/process qualification.

Gate outcomes are PASS, FAIL, INCONCLUSIVE or NOT_APPLICABLE. Missing evidence is not a pass.

## 10. Rights and source-access boundary

This EIS-authored specification does not require VRT source, REDS4 assets or third-party checkpoints. Existing VRT authorization status remains unchanged. No VRT source was fetched or inspected for this work. Future algorithm studies use EIS-authored models, independently licensed material, or explicitly authorized source snapshots.

## 11. Next deliverables

1. Approve one video task and service profile.
2. Freeze an architecture-neutral video I/O and quality contract.
3. Produce EIS-authored candidate algorithms/dataflow graphs.
4. Define candidate Tian-inspired interference operators independently of transformer attention.
5. Formalize mathematical semantics and approximation obligations in Lean.
6. Compare candidates against the same application contract before choosing an embodiment.

**Non-authorization:** no dataset/checkpoint acquisition, source inspection, execution, GPU, simulation, paid compute, foundry access, measurement, tapeout or fab control.
