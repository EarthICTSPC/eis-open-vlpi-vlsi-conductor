# EIS-CONTROLLER-THROUGHPUT-001
## Controller control-plane and streaming data-plane benchmark contract

**Version:** 0.1.0  
**Status:** DRAFT — pinned PicoRV32 RTL simulation adapter; FPGA board and workload budgets remain unresolved  
**Evidence policy:** No throughput, latency, energy, or hardware capability claim is accepted without a reproducible measurement artifact.

## 1. Purpose

Establish a reproducible, headless benchmark for the EIS RISC-V supervisory controller and its independent high-speed streaming datapath. The experiment measures the implemented system; it does not infer capability from theoretical MIPS, nominal clock frequency, or the optical symbol rate.

The controller is responsible for configuration, sequencing, feedback, interrupts, DMA setup, status, and telemetry. High-rate samples/symbols must move through dedicated hardware datapath resources (for example, FPGA logic, DMA, FIFOs, serializers, and ADC/DAC interfaces), not one CPU instruction per sample.

## 2. Scope and non-claims

In scope:
- CPU/firmware control-plane transaction rate and latency.
- Interrupt response, timer jitter, control-loop execution time, and CPU utilization.
- DMA/FIFO streaming throughput, sustained operation, backpressure, and data integrity.
- Concurrent operation: streaming continues while the controller performs its specified control workload.
- Machine-readable measurement reports archived by CI.

Not established by this experiment:
- Optical computation correctness or optical-device performance.
- 5-Gbaud electrical/optical signal integrity; that requires a separate physical signal-path test.
- DRC/LVS, foundry compatibility, photonic PDK qualification, or energy-efficiency claims.
- A guaranteed PicoRV32 performance figure before a concrete implementation and platform are selected.

## 3. Candidate architecture

- **Supervisory CPU:** PicoRV32 RTL is pinned for the first simulation target at `ef203c2b0a3fb793280f5114941416c425c5b461` (upstream source vendored unmodified under ISC license).
- **Simulation target:** Icarus Verilog + `vvp`; this is a cycle-counted RTL simulation, not an FPGA board measurement.
- **FPGA target:** board/device, synthesis toolchain, physical clock constraints and timing closure remain unselected.
- **Streaming model:** deterministic synthetic FIFO loopback in the testbench; it is not a selected FPGA DMA/FIFO IP implementation.
- **Control plane:** firmware and memory-mapped peripherals for configuration, phase-control sequencing, temperature/feedback, status, interrupts, and telemetry.
- **Streaming data plane:** hardware FIFO/DMA and interface logic; CPU is not in the per-sample/per-symbol path.
- **Evidence path:** deterministic test vectors, hardware/RTL counters, timestamps, raw run metadata, and JSON report.

The benchmark must record the exact CPU RTL revision/configuration, FPGA or ASIC target, clock domains, memory/bus configuration, firmware revision, toolchain versions, and peripheral implementation. If any are unknown, report them as UNKNOWN; do not substitute assumed values.

## 4. Workload references

The initial workload family under consideration is:
1. Tian-style MNIST ViT/KKA benchmark.
2. CIFAR-10 ViT/KKA extension.
3. SST-2 sentiment classification text benchmark.

These are workload references, not a frozen EIS optical graph or component count. The optical/digital partition, tensor dimensions, sequence lengths, batch sizes, update rates, and control deadlines must be supplied by a separately reviewed workload profile before performance qualification.

Tian's reported 5-Gbaud signal demonstration is a signal-path reference only. Gbaud is symbols per second, not automatically bits per second; bit rate depends on modulation order, lane count, framing, and encoding. Do not convert 5 Gbaud into a controller data-rate requirement without those parameters.

## 5. Required measurements

### 5.1 Control plane

Measure and report:
- CPU clock frequency and clock-domain configuration.
- Instruction count and cycle count for each benchmark operation; derive measured CPI.
- Register read/write transaction latency and completed transactions/s.
- SPI transaction throughput and latency at each tested transfer size.
- DAC/ADC command issue and completion latency where those peripherals exist.
- Interrupt assertion-to-handler and assertion-to-service-completion latency.
- Timer/control-loop period, execution time, worst-case jitter, and deadline misses.
- CPU busy fraction/utilization during idle, control-only, and concurrent streaming tests.
- p50, p95, p99, and maximum latency, with sample count and measurement method.

Do not report a single MIPS number as the acceptance result. Report operation-level measurements and the exact benchmark mix.

### 5.2 Streaming data plane

Measure and report independently of CPU instruction throughput:
- Payload bits/s, samples/s, and symbols/s where applicable (separate units).
- DMA payload throughput for each tested buffer size.
- FIFO depth, occupancy high-water mark, backpressure events, and stall cycles.
- Overflow, underflow, dropped, duplicated, reordered, and corrupted data counts.
- CPU utilization and control-plane latency while streaming is active.
- Sustained-run duration, input pattern, output checksum/hash, and clock-domain crossing configuration.

The data-plane test must include a deterministic loopback or equivalent source-to-sink integrity test. A theoretical bus-width × clock-rate calculation is not a measured result.

## 6. Acceptance criteria

The contract has two distinct gates.

### Gate A — measurement readiness

Pass only when:
- The exact controller/FPGA/RTL target and clock configuration are identified.
- The firmware, RTL, toolchain, and test-harness revisions are pinned.
- Control transaction types and test vectors are declared.
- A workload profile supplies numerical control deadlines, control transaction-rate requirements, and streaming payload/symbol-rate requirements.
- Every reported metric has a unit, measurement method, sample count, and raw evidence source.

### Gate B — measured performance

For each declared workload profile, pass only when all applicable conditions hold:
- Measured control transaction throughput is greater than or equal to the profile's required transaction rate.
- Measured p99 control latency and worst-case latency are within the profile's declared deadlines.
- Measured worst-case control-loop jitter is within the declared jitter budget; deadline misses equal zero.
- Measured sustained data-plane payload/symbol throughput is greater than or equal to the profile's required rate.
- The declared sustained-run duration is completed with zero overflow, underflow, dropped, duplicated, reordered, or corrupted payload units.
- Concurrent streaming does not cause a control-plane deadline miss.
- At least three independent runs produce reports; all runs pass. Report each run and the observed range; do not hide outliers.

**No numerical performance thresholds are frozen in v0.1.0.** The workload and hardware platform have not yet supplied the necessary rates, deadlines, clocking, interface widths, or modulation/framing assumptions. Null requirements are blockers for Gate A/B, not permission to invent targets. CI may validate this contract while correctly reporting performance qualification as NOT READY.

## 7. Required report format

Each run must produce a JSON report conforming to `report.schema.json` and include:
- Contract version and SHA-256.
- Platform/target identity and pinned revisions.
- Workload-profile identity and requirement values.
- Raw counters and derived metrics, with units.
- Run duration, repetitions, environmental/clock metadata.
- Integrity/error counters.
- Explicit status: `MEASURED_PASS`, `MEASURED_FAIL`, or `NOT_READY`.
- Evidence links or artifact paths.

A report marked `NOT_READY` must list each missing platform, workload, or measurement input. Missing values must never be silently replaced by defaults.

## 8. CI implementation sequence

1. Validate the contract YAML, required metric definitions, units, and explicit unresolved gates.
2. The first adapter now targets the pinned PicoRV32 RTL in Icarus Verilog. Add an FPGA-specific adapter after a board and its clock constraints are selected.
3. Run deterministic control-plane microbenchmarks and streaming loopback tests on a suitable simulator, FPGA runner, or hardware runner; label the execution environment.
4. Archive raw counters and the JSON report as workflow artifacts.
5. Evaluate Gate A and Gate B separately. A schema/contract CI pass is not a controller performance pass.

## 9. Resource and authorization boundary

- No cloud optical simulation, Tidy3D, PhotonForge, paid solver, FlexCredits, or foundry service is required or authorized by this contract.
- CI validation and local/RTL-level benchmarking must remain headless.
- Hardware purchases, paid runners, cloud resources, and any nonzero simulation credits require separate explicit authorization.

## 10. Current disposition

**DRAFT / NOT READY FOR PERFORMANCE QUALIFICATION.** The first RTL simulation target is selected and pinned. The adapter measures simulated cycles, retired instructions, MMIO transactions, and synthetic FIFO loopback throughput. Physical FPGA throughput still requires a selected board, clock constraints, real DMA/FIFO implementation, and numerical workload budgets.
