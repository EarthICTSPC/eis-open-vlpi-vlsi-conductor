# EIS-TIAN-VIDEO-OPERAND-DATAFLOW-001

**Status:** Draft architecture/dataflow investigation; no architecture selected.  
**Working research name:** Tian PTV (Photonic Tensor Video) — provisional EIS label only.  
**Track:** Video architecture exploration, separate from Lean proof repair.

## 1. Purpose and naming

This document starts the operand-schedule investigation for video workloads. “Tian PTV” is a provisional name for an EIS research direction extending the study of runtime-programmable photonic tensor/interference computing toward video workloads. It is not the name of a Tian-authored product, patent embodiment, or demonstrated video processor.

Use three distinct terms:

- **PTC demonstration:** the specific photonic transformer chip prototype reported by Tian et al. in PhotoniX (2025), including its reported 10-path A-side / shared B-side arrangement and its MNIST image-classification demonstration.
- **Tian-related patent disclosures:** patent documents must be identified by publication/application number and inventor/assignee before their embodiments are attributed. A patent's multiple embodiments and claims must not be collapsed into the PTC paper's particular fabricated demonstration.
- **EIS Tian PTV:** EIS's own exploratory video-VLPI research program. It may investigate alternative operand schedules, dimensions, time/wavelength/space multiplexing, arrays, tiling, buffering, and hybrid mappings. It does not inherit PTC's prototype dimensions by default.

## 2. Evidence boundary: what the published PTC demonstrates

Tian et al., “Photonic transformer chip: interference is all you need,” PhotoniX 6, 45 (published 31 October 2025), DOI: 10.1186/s43074-025-00182-7, describes a PTC prototype and a Kramers–Kronig attention (KKA) method.

The paper's prototype uses a left optical branch split into M independently modulated fields A_i(t), and a right branch modulated as B(t) then broadcast to M ports. The time-integrated interference readout is based on Re(A_i(t) B_i*(t)). The paper's ViT/MNIST demonstration reshapes a 28×28 image into 49 flattened 4×4 patches, projects to 10 dimensions, and adapts the position-encoded embedding to a 10×10 representation to align with the prototype's 10×1 processing-unit array.

**Interpretation:** the 10-path arrangement and 10×10 model representation are properties of this demonstration and its chosen mapping. They are not a universal limit on video tensors, a general VLPI dimension, or a requirement for EIS PTV.

The paper's scalable/time-multiplexed description is a conceptual operation/dataflow route, not by itself a measured video implementation. Keep experimental prototype results, numerical model results, and projected scaling claims separately labeled.

## 3. Patent and embodiment discipline

A patent can disclose multiple embodiments, alternatives, optional elements, system arrangements, and claim scopes. A fabricated or experimentally evaluated PTC embodiment is only one point in that larger design space.

For every patent used in this project, record:
- publication and application numbers;
- title, inventors, applicant/assignee, priority and publication dates;
- independent claims and relevant dependent claims;
- specific figures/paragraphs describing each embodiment under discussion;
- which features are mandatory claim limitations versus optional examples;
- relationship, if any, to the PhotoniX 2025 PTC paper and fabricated prototype.

Do not infer that every patent embodiment was built, tested, or used in the PTC paper. Do not infer that the patent grants EIS freedom to operate. This document is a technical architecture record, not a legal opinion.

**Open source-recovery item:** Art refers to a Tian patent describing multiple embodiments. The exact patent publication/application number has not yet been independently pinned down in this record. Do not substitute a similarly titled photonic-tensor patent by a different inventor or assignee. Add the exact document identifier and relevant embodiment citations when verified.

## 4. Critical dimensional rule

**Do not map a six-frame tensor onto Tian's ten optical paths by assumption.**

A six-frame temporal window describes a workload/model input dimension. M=10 in the PTC description denotes the number of independently modulated A paths in that particular prototype. These quantities belong to different abstraction levels.

No equality such as number_of_frames = M, number_of_tokens = M, or number_of_channels = M is permitted unless derived from an explicit, validated mapping for a selected model and candidate implementation.

Maintain separate symbols:
- workload dimensions: frame count/window, token count, spatial positions, channels/features, scales, heads, and tensor shapes;
- compute schedule: operand vectors/matrices, reduction indices, sequential passes, reuse and accumulation;
- implementation dimensions: independent modulators, broadcast destinations, optical paths, wavelengths, time slots, detectors, electronic lanes, tiles, and cores.

Any mapping among these must be specified by a mapping function or schedule, with its tiling, padding, reuse, fan-out, synchronization, and buffering costs.

## 5. Workload selection remains independent of chip topology

The candidate first workload remains four-times video super-resolution (VSR4), subject to a reproducible electronic baseline and exact benchmark protocol. A six-frame temporal window is only a candidate model context until confirmed from the chosen reference implementation and checkpoint.

The model's actual computation graph—not an imagined six-frame optical tensor—must determine:
- which features are extracted from each frame;
- which features interact across frames, patches, channels, and scales;
- which operations are linear projections, attention, alignment/warping, nonlinearities, normalization, upsampling, or reconstruction;
- which intermediate values are reused, buffered, or recomputed;
- which operations are candidates for optical interference and which remain electronic.

The first executable target should be one precisely identified model block and one reproducible input sample/sequence, not an entire video model mapped onto the prototype.

## 6. Operand-schedule questions

For each selected operation, document the following without assuming a fixed A/B semantic assignment:

1. **Operation identity:** exact model name, layer/block, tensor names, shapes, dtype/precision, and source-code location.
2. **Presented values:** which frame, patch, channel, scale, and temporal-position features are operands?
3. **A schedule:** values assigned to independent optical fields A_i(t), path count M, ordering, and update cadence.
4. **B schedule:** values assigned to B(t), whether broadcast or replicated, update cadence, and destinations.
5. **Pairing:** exact operand pairings at each interference site and reduction index.
6. **Temporal schedule:** distinction between video-frame time and optical/electrical symbol or modulation time; synchronization, skew, settling, and buffering.
7. **Readout:** detector observable, balanced-detection convention, integration interval, calibration, noise, and numeric output representation.
8. **Accumulation/reuse:** partial sums, repeated passes, electronic accumulation, data reuse, and intermediate storage.
9. **Control/reprogramming:** DAC/driver updates, phase-shifter settings, thermal/electrical energy, settling, calibration, and crosstalk.
10. **Fallback mapping:** electronic implementation for any operation not mapped optically.

For the Tian paper's convention, preserve the cross-term as Re(A_i(t) B_i*(t)); do not silently substitute an imaginary cross-term or an ordinary real-valued product. Where the full detector equation is used, retain the intensity terms and explain the balanced-detection cancellation assumptions.

## 7. Required common ledger

| Item | Required data | Provenance |
|---|---|---|
| Model tensors and operation shapes | Exact graph-derived shapes, sequence/frame context, precision | SOURCE_REPORTED / DERIVED |
| A/B operand schedule | Values, indices, timing, path count, broadcast fan-out | DERIVED / ASSUMED |
| Optical device parameters | Modulator transfer, phase/amplitude response, loss, bandwidth | SOURCE_REPORTED / SIMULATED / MEASURED |
| E/O and O/E | DAC/driver, laser, detector/TIA/ADC energy and latency | SOURCE_REPORTED / DERIVED / MEASURED |
| Timing | Video cadence versus optical symbol rate, skew, settling, integration | SOURCE_REPORTED / DERIVED / MEASURED |
| Memory/data movement | Buffers, bytes, bandwidth, reuse, electronic accumulation | DERIVED / MEASURED |
| Numeric error | Noise, drift, quantization, detector ENOB, accumulated error | DERIVED / SIMULATED / MEASURED |
| Task quality | PSNR, SSIM, and separately LPIPS under a frozen protocol | SIMULATED / MEASURED |
| Complete-system cost | Energy, latency, throughput, area, control and host work | DERIVED / SIMULATED / MEASURED |

Unknowns remain UNKNOWN; do not fill missing hardware data with values inferred from the 10×1 prototype.

## 8. Staged investigation

**G0 — Source and scope recovery**
- Verify the exact Tian patent publication/application number referred to by EIS.
- Extract and index the relevant alternative embodiments separately from the published PTC prototype.
- Pin the paper version and supplementary information.

**G1 — Electronic workload trace**
- Freeze one VSR4 reference model/checkpoint and benchmark protocol.
- Trace one selected block with exact tensor shapes and source locations.
- Export a machine-readable operator trace and sample operand tensors.

**G2 — Abstract operand schedule**
- Derive A/B candidate schedules from the real operation.
- Keep workload, schedule, and implementation dimensions separate.
- Compare sequential, spatially parallel, time-multiplexed, wavelength-multiplexed, tiled, and hybrid options only where supported by the workload.

**G3 — Cost/error accounting**
- Estimate data movement, modulation count/rate, fan-out, integration, readout, buffering, and complete E/O/O/E costs.
- Mark assumptions and unknowns explicitly.
- Compare against the electronic baseline at matched output quality.

**G4 — Formalization and simulation decision**
- Formalize only selected schedule invariants and interface contracts.
- Run deterministic numerical tests before any photonic solver work.
- Paid simulation remains gated by source recovery, model/operand trace, and accounting.

## 9. Explicit non-claims

This document does not claim:
- that Tian's PTC demonstrated video inference;
- that its ten A paths correspond to ten frames, channels, heads, or tokens;
- that a six-frame model context requires six or ten optical paths;
- that patent embodiments were fabricated or experimentally validated;
- that amplitude–phase coupling automatically improves video quality or energy;
- that optical interference is lower energy at the complete-system boundary;
- that EIS has selected a PTV architecture or qualified a device.

## 10. Primary references

- Ye Tian et al., “Photonic transformer chip: interference is all you need,” PhotoniX 6, 45 (2025), DOI: 10.1186/s43074-025-00182-7. Published 31 October 2025.
- Patent source: pending exact identifier recovery from Art's referenced Tian patent. Do not treat unrelated PTC patent publications as the source until inventor/assignee and document identity are verified.

**Current decision:** adopt “Tian PTV” only as a provisional EIS research label; keep VSR4 as a candidate workload; do not inherit PTC's M=10 topology; recover patent identity and embodiments; trace the real electronic model before defining an optical schedule.


## 11. Patent landscape knowledge-base link

The source-checked patent register is maintained separately at:
[knowledge/patents/EIS-TIAN-PHOTONIC-PATENT-LANDSCAPE-001.md](../knowledge/patents/EIS-TIAN-PHOTONIC-PATENT-LANDSCAPE-001.md).

That register identifies US12530425B2 and US12387095B2 as verified US grants at the bibliographic level in the 14 December 2026 review, records the CN112232503B / WO2021248810A1 family, CN112232504B and CN110956259B, and marks CN120671752A and CN119937993A as unresolved leads. It explicitly distinguishes patent disclosures from the 2025 PTC paper and does not make a freedom-to-operate conclusion.


## 12. Patent embodiment-to-PTC comparison

A source-grounded comparison of CN112232504B's independent/dependent claim groups and disclosed MZI, microring, SOA, projection/readout, cascade and recurrent embodiments against the 2025 PTC paper is maintained at:

[knowledge/patents/EIS-TIAN-PATENT-EMBODIMENT-PTC-COMPARISON-001.md](../knowledge/patents/EIS-TIAN-PATENT-EMBODIMENT-PTC-COMPARISON-001.md)

The comparison's key result is deliberately bounded: the patent describes a broader set of amplitude–phase-coupled photonic nonlinear-processing embodiments; the PTC paper reports an MZI-based 10×1 prototype and MNIST experiment. Component/function-level overlap is supported, but exact embodiment identity is not established. Microring, SOA, high-pass receiver and recurrent variants are patent disclosures, not demonstrated PTC features in the cited paper.

**Next gate remains G1:** freeze one exact VSR model/checkpoint/protocol and trace one actual operator block. Derive A/B operands only from its tensors and data dependencies. No architecture selection and no paid photonic simulation yet.


## 12. G1 electronic workload trace: VRT / REDS4

The first source-derived workload/operator trace is now recorded:

- [EIS-VRT-REDS4-G1-ELECTRONIC-TRACE-001.md](traces/EIS-VRT-REDS4-G1-ELECTRONIC-TRACE-001.md)
- [Machine-readable operator trace](traces/EIS-VRT-REDS4-G1-OPERATOR-TRACE-001.json)
- Source trace commit: `a544aebffc941342716f10e287b6a0c7b8c85a5a`
- JSON commit: `c854e79cafeee893ba415af8800fa09a4a22c3e8`

Pinned upstream VRT source: `JingyunLiang/VRT@ed9498a9de21d80cde744b9ab5d3986e1a3bac83`, task `001_VRT_videosr_bi_REDS_6frames`, benchmark REDS4, ×4 bicubic video SR.

**Important source-level finding:** task 001's `pa_frames=2`, despite its six-frame task/window label. The model uses a six-frame temporal self-attention window and a separate two-frame flow-guided alignment path. Its official test harness processes 40-frame temporal tiles with overlap 2. These are three different dimensions and must not be conflated.

The primary traced operation is Stage 1's first temporal mutual-attention block: Q/K/V projections, self-attention, two directional cross-group QKᵀ score calculations, softmax and V aggregation. A companion trace records the six-frame self-attention window. Derived tensor shapes are documented, but no runtime activation values are claimed.

**G1 is not fully closed:** checkpoint SHA-256, REDS4 sample hashes, actual Q/K/V activation capture, and official full REDS4 PSNR/SSIM run remain pending. No optical topology is selected; no six-frames-to-six-paths mapping; no paid photonic simulation.
