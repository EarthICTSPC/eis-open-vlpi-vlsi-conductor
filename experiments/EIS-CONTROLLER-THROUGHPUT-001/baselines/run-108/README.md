# Controller RTL baseline — workflow run 108

**Disposition:** Preserved first successful executable controller benchmark baseline.  
**Workflow:** [EIS Logical to Physical 001 run #108](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/48715894833)  
**Run ID:** `48715894833-1`  
**Baseline commit:** `fd341482a92d8662af9ccb7bac575cf357894595`  
**Workflow artifact:** `eis-logical-to-physical-001-gdsfactory-candidate`, artifact ID `16487708170`  
**Artifact SHA-256:** `ee8a6dda9a1f040df12862d1a2815ad96a11326ddc60ac28b0acd1d9b90d8685`  
**Original controller contract SHA-256:** `42e4732106d159e13c5444965713a4ec76dfb6bed2c82662cb6a01e5ef829388`

## Recorded measurements

- PicoRV32 retired instructions: 108
- Simulated cycles to control completion: 357
- Cycles per retired instruction: 3.30556
- MMIO transactions: 36
- Stream payload: 256 words / 1,024 bytes
- Stream duration: 321 simulated cycles
- Stream rate: 0.797508 words per simulated cycle
- FIFO depth / high-watermark: 16 / 16 words
- FIFO full / empty stall cycles: 46 / 1
- Integrity counters: zero overflow, underflow, dropped, duplicated, reordered, and corrupted units

## Interpretation and limitations

This baseline is a cycle-counted Icarus Verilog simulation of pinned PicoRV32 RTL and a deterministic **synthetic testbench FIFO loopback**. It is not a physical FPGA measurement, a DMA implementation, a sustained real-time throughput measurement, or timing closure. Clock frequency is null. Performance qualification remains **NOT_READY**.

The original archived simulator log contains the Icarus warning that the ten-word firmware image was shorter than the testbench's requested 256-word `$readmemh` range. The subsequent cleanup commit initializes the modeled memory deterministically and loads the exact ten-word image range; the benchmark test now asserts that this warning is absent. The original baseline report and artifact remain unchanged as historical evidence.

## Workload-budget freeze

No application workload budget is frozen by this baseline. The contract identifies MNIST ViT/KKA and CIFAR-10 ViT/KKA as workload references and SST-2 as proposed; it keeps the 5-Gbaud demonstration as a signal-path reference only. Tensor dimensions, batch/sequence sizes, update rates, control deadlines, transaction-rate requirements, streaming payload/sample/symbol rates, and sustained duration remain unresolved. Do not infer a controller requirement from the 5-Gbaud figure or from the synthetic 256-word test.

