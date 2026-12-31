# EIS-TIAN-PARALLELISM-SPACE-001
## Research assignment: useful parallelism in Tian KKA VLPI

**Status:** DRAFT / NOT DISPATCHED. Research only; no topology, fabrication or tapeout authority.

### Question
Which combinations of spatial, wavelength, temporal, multi-core and multi-tile parallelism increase accepted useful work per joule after distribution, detection, control, memory movement, calibration, thermal and packaging costs?

### Background and boundary
The 2025 Tian PTC is a small 10×1 demonstration. Its paper describes time-multiplexed operand application and KKA computation using interference and amplitude–phase coupling. This does not establish a wafer-scale KKA fabric. A separate wafer-scale optical interposer reportedly demonstrated 1-to-100 equal-power distribution; treat that as a distribution precedent only, not Tian compute evidence.

### Work packages
1. Define useful-work units and workloads: KKA attention, MVM, MMM, transformer prefill and autoregressive decode.
2. Build a taxonomy: spatial channels, WDM, time slots, replicated KKA cells, tiles, wafer distribution and multi-wafer.
3. Specify operand mapping, fan-out/fan-in, synchronization, calibration and electronic interfaces for each dimension.
4. Model optical power/loss, detector/readout throughput, heater/control overhead, thermal cross-talk, source power, memory/KV-cache movement and utilization.
5. Identify shared-resource bottlenecks; do not multiply ideal parallelism factors without accounting for common limits.
6. Define experiments from one tile through multi-tile and interposer systems.

### Required outputs
- Parallelism-space report with definitions, feasible combinations and evidence labels.
- Workload × parallelism × resource mapping table.
- Bottleneck model with equations, assumptions, parameter provenance and sensitivity.
- Evidence register: SOURCE_REPORTED / MEASURED / SIMULATED / DERIVED / ASSUMED / UNKNOWN.
- Reproducible model and Lean definitions for interface/invariant claims where appropriate.

### Acceptance criteria
- Every numerical input has source, units, version and evidence class.
- Report useful throughput, end-to-end latency, energy per accepted useful operation, area and utilization—not peak optical operations alone.
- Separate paper-demonstrated, independently reproduced, simulated and hypothetical capabilities.
- Preserve negative results, uncertainty, model inputs and hashes.
- No energy advantage claim without a fair full-system baseline.

### Exclusions
Do not assume one optical channel equals one model head or that all transformer operations are photonic. No paid services, foundry access, procurement or fabrication.
