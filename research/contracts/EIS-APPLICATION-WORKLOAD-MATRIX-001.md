# EIS-APPLICATION-WORKLOAD-MATRIX-001

**Status:** DRAFT  
**Version:** 0.1.0  
**Owner:** Earth ICT, SPC (EIS)  
**Authority:** Research contract; no device, architecture, or tapeout qualification  
**Independence:** This contract proceeds independently of REDS4 G1 execution.

## 1. Purpose

Establish an application-specific, evidence-backed matrix of computational workloads that EIS may target with photonic or hybrid photonic-electronic inference.

The matrix answers:

> What computation does the application actually require, at what dimensions and rates, with which operands changing at runtime, and under what numerical and system constraints?

It must not assume that one published photonic-transformer demonstration, one neural-network family, or one dataset represents the full application space.

## 2. Governing principles

1. **Application before embodiment.** Characterize workload requirements before selecting MZI, microring, SOA, or another physical implementation.
2. **Separate reported facts from EIS measurements.** Every field carries provenance: `SOURCE_REPORTED`, `REPRODUCED`, `MEASURED`, `SIMULATED`, `INFERRED`, or `UNRESOLVED`.
3. **No silent imputation.** Unknown dimensions, rates, operand schedules, precision, or quality thresholds remain `UNRESOLVED`.
4. **Preserve electronic baselines.** Photonic substitution is evaluated against a pinned, functioning electronic implementation.
5. **Measure useful work, not proxy throughput alone.** Report application quality and latency alongside energy, data movement, and resource use.
6. **No automatic KKA equivalence.** A tensor operation that resembles an attention equation is not presumed replaceable until the operand schedule, numerical behavior, and data dependencies are established.
7. **No benchmark-to-product extrapolation.** Dataset results qualify only the stated model, configuration, data split, and execution environment.

## 3. Scope

In scope:
- Image classification and image-transformer workloads.
- Video restoration: super-resolution, denoising, deblurring, interpolation, and space-time super-resolution.
- Attention and matrix operations within those workloads.
- Convolution, normalization, activation, reduction, memory movement, buffering, and electronic control surrounding candidate photonic operations.
- Static weights versus runtime-dynamic inputs, weights, masks, and optical programming.
- Application quality, numerical tolerance, latency/throughput, and energy accounting requirements.

Out of scope:
- Declaring any photonic device physically qualified.
- Claiming measured EIS energy savings before measurement.
- Freezing a chip topology, pad count, package, or tapeout.
- Replacing REDS4 G1's dataset custody and benchmark gates.
- Treating patent embodiments as experimental demonstrations.

## 4. Required workload record

Each matrix row MUST include these fields. If unavailable, use `UNRESOLVED` and identify the evidence needed.

| Field | Required content |
|---|---|
| `workload_id` | Stable EIS identifier |
| `application` | User-facing task and intended use |
| `dataset` | Name, version/release, split, provenance, license/access conditions |
| `model` | Repository, immutable commit, checkpoint hash, model/config identifiers |
| `input_shape` | Spatial dimensions, channels, sequence/window length, batch |
| `output_shape` | Output dimensions and semantic meaning |
| `target_rate` | Frames/s, images/s, requests/s, or explicit unknown |
| `quality_metrics` | Metric names, units, reference protocol, acceptance thresholds |
| `operation_graph` | Ordered/connected operation inventory with tensor dimensions |
| `attention_sites` | Head count, Q/K/V dimensions, token counts, masks, bias, normalization, SoftMax locations |
| `operand_schedule` | For every candidate operation: which operands are static or dynamic, when they change, and their source |
| `data_movement` | Bytes moved, reuse, buffering, memory hierarchy, transfer boundaries |
| `electronic_baseline` | Hardware/software, precision, runtime, quality, energy measurement method |
| `constraints` | Latency, quality, power/energy, thermal, memory, and deployment constraints |
| `evidence_refs` | Immutable links/hashes to source, configs, logs, outputs |
| `open_questions` | Explicit unresolved obligations |

### 4.1 Operand schedule vocabulary

Use these labels independently; do not collapse them into “dynamic data”:

- `DYNAMIC_INPUT`: application input changes per image, frame, or request.
- `DYNAMIC_WEIGHT`: model weights change at runtime.
- `DYNAMIC_MASK_OR_BIAS`: attention mask or bias changes at runtime.
- `DYNAMIC_OPTICAL_PROGRAM`: physical optical transfer configuration changes at runtime.
- `STATIC_PARAMETER`: parameter fixed for the evaluated model/run.
- `DERIVED_INTERMEDIATE`: value computed by an earlier operation in the same inference.

For each operand record its update cadence, dimensionality, precision, fan-out, and whether it must be independently addressable at the photonic boundary.

## 5. Initial application portfolio (candidate rows, not completed evidence)

| Workload ID | Application / dataset candidate | Primary question | Initial status |
|---|---|---|---|
| `WL-IMG-TIAN-001` | Tian-style image classification; MNIST and CIFAR-10 as paper-reported datasets | Can EIS reproduce the stated interference/attention primitive and its numerical behavior? | `SOURCE_REPORTED`; EIS reproduction `UNRESOLVED` |
| `WL-VID-REDS4-001` | Video super-resolution; REDS4 with VRT `001_VRT_videosr_bi_REDS_6frames` | What are the real temporal-window, attention, quality, and data-movement demands? | G1 preparation exists; execution remains independently gated |
| `WL-VID-DENOISE-001` | Video denoising; Set8 and/or DAVIS, subject to pinned protocol | Does candidate attention substitution preserve temporal consistency and denoising quality? | `UNRESOLVED` |
| `WL-VID-DEBLUR-001` | Video/image deblurring; GoPro and/or a pinned video protocol | Which motion and feature operations are candidates for photonic acceleration? | `UNRESOLVED` |
| `WL-VID-INTERP-001` | Frame interpolation; Vimeo-90K/UCF101 subject to pinned protocol | What temporal correspondence and motion operations dominate? | `UNRESOLVED` |
| `WL-VID-STSR-001` | Space-time super-resolution; a pinned benchmark such as Vid4/Vimeo-90K-T | What joint spatial-temporal operations are required? | `UNRESOLVED` |

Dataset names in this table are candidate portfolio entries only. Before execution, pin exact dataset releases, splits, preprocessing, licenses, model/checkpoint versions, and evaluation scripts. Do not combine metrics across incompatible protocols.

## 6. Operation-level classification

For each model, produce an operation inventory and classify every operation as one of:

- `PHOTONIC_CANDIDATE`
- `ELECTRONIC_REQUIRED`
- `HYBRID_CANDIDATE`
- `UNRESOLVED`

At minimum inspect:
- Q/K/V projections and their weight/input update cadence.
- QK interaction and any scaling, positional bias, or shifted-window mask.
- SoftMax or other normalization/nonlinearity.
- Attention-times-V.
- Convolution and projection layers.
- Residual paths, normalization, activation, pooling/reduction.
- Tensor reshaping, transposition, buffering, memory movement, and synchronization.

A candidate operation must specify its exact mathematical function, operand dimensions, numerical precision/tolerance, input/output representation, and interface assumptions. “Attention” alone is not a sufficient operation definition.

## 7. Acceptance gates

### G0 — Contract integrity
- This contract is versioned and reviewed.
- Field definitions and provenance vocabulary are stable.
- Unknowns remain explicit.

### G1 — Workload custody
- Dataset, split, model source, checkpoint, configuration, preprocessing, and evaluation code are pinned.
- Input and reference artifacts are hashed.
- License/access constraints are recorded.

### G2 — Workload characterization
- Operation graph and tensor dimensions are extracted from the pinned implementation.
- Attention sites and operand schedules are documented.
- Data movement and electronic baseline are measured or explicitly marked unavailable.
- Quality metrics and acceptance thresholds have reproducible protocols.

### G3 — Substitution candidate
- Each proposed photonic substitution has a mathematical contract.
- Dynamic/static operand distinctions and update cadence are explicit.
- Numerical error budget and end-to-end quality impact are defined.
- Electronic fallback and hybrid partition are documented.

### G4 — Evidence-backed comparison
- Electronic and candidate implementations use identical pinned inputs and quality protocols.
- Latency, energy, quality, and resource boundaries are reported with measurement method and uncertainty.
- No energy advantage is claimed from simulation-only or incomplete measurements.

## 8. Deliverables

1. Machine-readable workload records (schema to be added after field review).
2. Per-model operation graphs and operand schedules.
3. Pinned electronic baseline records.
4. Candidate operation/substitution map.
5. Evidence index with immutable artifact hashes.
6. Open-obligation list and gate decision.

## 9. Relationship to REDS4 G1

REDS4 G1 remains an independent workload execution and input-custody effort. This contract may consume its verified artifacts when available, but it does not block or redefine G1. Conversely, REDS4 G1 passing its input-custody checks does not satisfy this contract's workload-characterization or photonic-substitution gates.

## 10. Non-claims

This contract does not claim:
- Tian's reported results have been independently reproduced by EIS.
- REDS4 has been run or any video quality metric measured.
- KKA replaces SoftMax or all attention operations in VRT.
- A video workload requires a particular number of optical ports, modulators, pads, or detectors.
- Any device embodiment has a proven energy, area, bandwidth, or accuracy advantage.

## 11. References and source discipline

- Ye Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025), DOI: 10.1186/s43074-025-00182-7. Treat paper values as `SOURCE_REPORTED` until independently reproduced.
- JingyunLiang/VRT repository and its pinned REDS4 task/configuration. Treat repository claims as source-reported; execution outputs must be generated and hashed by EIS.
- Patent records are disclosure sources, not proof of fabricated or measured embodiments. See `EIS-PHOTONIC-EMBODIMENT-MATRIX-001`.

## 12. Change control

Any change to workload definitions, required fields, provenance vocabulary, acceptance gates, or metric protocol requires a version increment and recorded rationale. Do not overwrite prior evidence; create a new run/version.
