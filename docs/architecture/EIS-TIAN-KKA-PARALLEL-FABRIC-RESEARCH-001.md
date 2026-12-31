# EIS-TIAN-KKA-PARALLEL-FABRIC-RESEARCH-001
## Reboot computing: what parallelism is actually useful?

**Status:** ARCHITECTURE RESEARCH NOTE / DRAFT  
**Date:** 2026-12-31  
**Related assignments:** PARALLELISM-SPACE-001; MULTIHEAD-ARCHITECTURE-001; ROPE-OPTICAL-001; WAFER-SCALE-ROADMAP-001; KKA-FABRIC-001.

## 1. Thesis

The design target is not maximum optical parallelism. It is **maximum accepted useful work per joule at the system boundary**, subject to accuracy, latency, area, yield, calibration and reliability constraints.

Parallelism is useful only while added compute capacity is supplied with operands, synchronized, calibrated, read out and kept within thermal and optical budgets. A hundred-way optical splitter is not a hundred-way KKA processor. A hundred compute lanes are not useful if detector, memory or calibration resources serialize the result.

## 2. Evidence boundary

The Tian 2025 PTC is a 10×1 test-bench demonstration. Its paper describes MZI-based KKA cells, a shared B operand broadcast to channels, interference and balanced readout, with time multiplexing described for matrix operations. Its small ViT experiment uses two logical heads. These results support investigation of KKA-specific mappings; they do not demonstrate LLM-scale, wafer-scale or production-scale compute.

A separate wafer-scale optical interposer result reports 1-to-100 equal-power distribution. Treat this as evidence that wafer-scale optical power distribution has been demonstrated in a distinct interposer context. It does not establish KKA arithmetic, phase-coherent reference distribution under compute load, low-loss multi-tile routing, detection, thermal stability, yield or end-to-end useful throughput. Pin the exact source record and experimental conditions before numerical reuse.

The paper's mention of MZI-based RoPE is a proposed extension, not a PTC demonstration. RoPE is a model-level positional rotation applied to Q/K pairs, not a photonic compute primitive by itself.

## 3. Five parallelism dimensions

| Dimension | Potential gain | Primary cost / bottleneck | Evidence needed |
|---|---|---|---|
| Spatial channels | Simultaneous KKA lanes | Splitter loss, footprint, phase matching, detector count | Measured lane scaling and lane-to-lane error |
| Wavelength (WDM) | Multiple streams on shared paths | Source/comb design, filtering, dispersion, cross-talk, wavelength calibration | Channel isolation and full link budget |
| Temporal | Reuse cells across time slots | Serialization, settling, phase drift, throughput ceiling | Slot rate under real calibration and readout |
| Multi-core / multi-tile | Replicate compute capacity | Inter-tile links, synchronization, aggregation, yield | Multi-tile end-to-end demonstration |
| Wafer-scale / multi-wafer | Large fabric and distribution | Interposer loss, thermal gradients, warpage, repair, test and yield | Wafer-level system test with compute and readout |

These dimensions are not independent multipliers. They compete for source power, routing, detector bandwidth, control bandwidth, memory bandwidth and thermal headroom.

## 4. LLM heads: logical partition, not physical floorplan

A transformer head is a logical attention partition over model dimensions. Physical mapping is a scheduling and resource-allocation decision. Plausible mappings include multiple heads time-multiplexed on a tile, one head spread over tiles, multiple heads in parallel, or hierarchical head groups. The best choice can differ between prefill and decode.

Prefill exposes broad token and matrix parallelism. Decode advances token-by-token and can be dominated by KV-cache reads, memory movement, synchronization and small-batch utilization. A fabric optimized for prefill may be poor for decode. EIS should report both separately.

Do not set physical tile count equal to model head count by default. Determine mapping from tensor dimensions, sequence length, batch, KKA cell capacity, readout, link budgets and utilization.

## 5. RoPE belongs at the model/operand boundary

RoPE rotates paired Q/K dimensions by a position-dependent angle. The mathematical pair transform is a 2D rotation; an ideal complex representation is multiplication by a unit-magnitude phase factor. An MZI may be a candidate physical mechanism, but a phase shifter alone does not prove the complete RoPE mapping.

Proof chain:
1. Pin the exact RoPE convention and source.
2. Prove real-pair and complex-field representations equivalent.
3. Map the transform to an optical phase/port convention.
4. Prove relative-position behaviour through Q/K and the KKA operator.
5. Quantify phase and amplitude error with sourced device parameters.

No RoPE implementation claim is warranted until this chain is complete.

## 6. Candidate floorplan and packaging hierarchy

Use a hierarchy rather than a single giant matrix floorplan:

- **Tile:** local KKA cells, short optical paths, reference and monitor taps, balanced detectors/readout, local heater control and thermal zoning.
- **Package:** replicated tiles, electronic control/memory chiplets, optical input/output, calibration spine and serviceable interfaces.
- **Interposer:** distribution, reference routing, tile-to-tile optical links and aggregation; assess SOI compute with optional SiN distribution as a boundary choice, not a foregone conclusion.
- **Wafer:** many tiles plus distribution/aggregation and power/control infrastructure, with test and repair access designed in.
- **Multi-wafer:** only if a single-wafer fabric demonstrates a useful scaling limit.

The 1-to-100 interposer result motivates studying distribution networks at T3. It does not justify beginning with wafer-scale KKA compute. Standardize the T1 tile boundary early; defer wafer-scale fabrication until replicated tile evidence supports it.

## 7. What must be measured to call parallelism useful?

For every candidate architecture, report:
- Accepted useful KKA operations/s and model tokens/s at stated accuracy.
- Prefill throughput and decode latency separately.
- End-to-end joules per accepted useful operation and per token.
- Optical source, heater, control, detector, ADC/DAC, memory and cooling energy.
- Total occupied area, split into compute, optical routing, electrical routing, detection, control, memory and package.
- Optical loss, reference-phase error, calibration time and drift.
- Utilization, queueing, synchronization and idle capacity.
- Tile/package yield assumptions, repairability and fault containment.

Use matched workload, accuracy, latency target, batch, sequence length, model and system boundary for comparisons. Peak optical TOPS/W is not an adequate system metric.

## 8. Amdahl-style screening model

Let p be the baseline execution-time fraction that is parallelizable, N the ideal parallel resources, and h(N) normalized overhead from communication, calibration, readout, memory and synchronization. A first-order speedup model is:

S(N) = 1 / ((1-p) + p/N + h(N)).

This is a screening model, not a validated Tian performance model. Replace h(N) with measured or physically justified components and avoid double counting. Energy and area must be modelled separately. The useful operating point is not necessarily the largest N: it is the N that improves the required workload metric while respecting accuracy, energy, latency, area, thermal and yield constraints.

Sweep N across replicated lanes/tiles and plot useful throughput, latency, joules/useful operation, total area, utilization and error. Report the knee and failure boundary, not only the maximum.

## 9. Recommended decision sequence

1. Reproduce and parameterize one KKA tile and its detector/control boundary.
2. Demonstrate two and then several independently observable tiles.
3. Measure shared-source and reference distribution, aggregation and calibration overhead.
4. Compare spatial, WDM and temporal scaling individually before combining them.
5. Run separate prefill and decode workload studies, including electronic memory/KV-cache.
6. Compare candidate topologies using complete area, loss, energy, latency and yield budgets.
7. Introduce wafer-scale interposer integration only when multi-tile data identifies a bottleneck that wafer-scale distribution can solve.

## 10. Decision rule

**Do not ask “How many lanes can we put on the wafer?” Ask “At what scale does another lane still increase accepted useful work per joule and reduce workload latency after all overheads?”**

The answer may differ for prefill, decode, model size and package generation. The architecture must preserve that flexibility.

## 11. Evidence and open questions

All quantitative claims must link to source packets, exact conditions and hashes. Unknowns include KKA tile scaling limits, WDM compatibility with KKA operand representation, multi-tile phase/reference distribution, readout bandwidth, calibration frequency, KV-cache integration, wafer-scale yield and repair. No energy advantage or wafer-scale compute capability is claimed here.
