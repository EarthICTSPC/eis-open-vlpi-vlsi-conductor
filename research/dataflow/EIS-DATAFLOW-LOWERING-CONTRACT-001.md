# EIS-DATAFLOW-LOWERING-CONTRACT-001

**Status:** Draft research contract; not an implementation specification.  
**Date:** 2026-12-14

## 1. Objective

Define obligations for transforming a workload computation into a finite heterogeneous execution plan. The plan may contain CPU/GPU/VLSI operators and, only when separately justified, VLPI operators. Lowering must preserve workload semantics while making scheduling, communication, buffering, resource constraints and evidence explicit.

## 2. Pipeline and stage contracts

| Stage | Input | Output | Required invariant |
|---|---|---|---|
| Import/normalize | Framework graph, config, weights, input contract | Canonical workload IR | No lost axes, dependencies, precision or side effects |
| Semantic analysis | Canonical graph | Typed operator/dataflow graph | Every edge has producer, consumer, tensor semantics and lifetime |
| Dependency analysis | Typed graph | Dependency DAG / recurrence model | Data/control dependencies and iteration boundaries explicit |
| Partition | Graph + resource capabilities | Operator/task clusters | No dependency or required ordering is dropped |
| Schedule | Clusters + rates/latencies | Time/partial-order schedule | Precedence, occupancy and stream ordering respected |
| Allocate | Schedule + finite resources | Resource and buffer assignments | Capacity and concurrent-use limits respected |
| Place/route | Assignments + topology | Logical routes / virtual netlist | Every communication path is legal and accounted |
| Verify | Plan + contracts | Proof/test report | Deadlock, race, ordering, capacity and numerical obligations addressed |
| Emit | Verified plan | Constraints and implementation handoff | Output is deterministic, versioned and traceable |
| Observe | Executed implementation | Runtime/electrical/optical evidence | Measurements tied to exact artifacts and boundaries |

## 3. Minimum IR concepts

Represent operator identity/version and mathematical definition; input/output tensor rank, named axes, shapes, strides and element types; precision/rounding/saturation and complex conventions; static parameters versus runtime operands; dependencies, control predicates, iteration and recurrence; token/stream identity and frame/window identifiers; ordering and multiplicity; data lifetime/ownership/reuse; required rate, burst, latency and throughput; resource capability and finite capacity; buffer depth, credits and backpressure; placement constraints and communication paths; error tolerance and quality contract; evidence provenance and source hashes.

A tensor shape alone is not an operand schedule. A graph edge alone is not a buffer or physical route.

## 4. Dataflow execution semantics

For every operation, define:
1. required input tokens/stream items;
2. matching rule for activation/context identifiers;
3. enable/firing condition;
4. consumption semantics (consume-on-fire, peek, multicast, retained state);
5. output production and ordering;
6. behavior when an output buffer is full;
7. cancellation, reset, retry and error behavior;
8. finite-resource arbitration.

Distinguish abstract unbounded channels from finite hardware FIFOs. A proof under unbounded-channel assumptions does not establish deadlock freedom with finite buffers.

## 5. Scheduling and mapping obligations

A schedule identifies precedence constraints; operator latency and initiation interval when measured/specified; resource occupancy; concurrent instances and activation tags; communication transfer and synchronization; buffer production/consumption rates; stalls, backpressure and arbitration; deterministic replay inputs.

A mapping identifies logical operator to resource; logical stream to route; source/destination ports; fan-out/fan-in implementation; storage/buffer ownership; timing domain crossing; route/resource capacity; reconfiguration/calibration action.

Do not infer physical port mappings from row-major/column-major storage conventions.

## 6. Heterogeneous VLPI–VLSI operator contract

### Mathematical contract
- exact function y=f(x,theta);
- operand shapes, axes, ordering and conjugation;
- static versus dynamic operands;
- precision and acceptable numerical error;
- linear, bilinear, nonlinear or stateful classification;
- equivalence/approximation relation to reference operator.

### Encoding and timing
- complex optical field encoding;
- electrical-to-optical conversion and modulator controls;
- symbol/frame schedule and alignment;
- synchronization and calibration dependencies;
- fan-out, reuse and reconfiguration behavior.

### Optical and readout
- propagation/interference operation;
- detector observable and sign/normalization convention;
- detector bandwidth and dynamic range;
- photodetector/BPD, TIA and ADC chain;
- noise, drift, crosstalk and loss model;
- output validity and error reporting.

### System integration
- buffers before and after VLPI;
- backpressure and overflow policy;
- control/driver/laser/thermal energy;
- electronic work not offloaded;
- reset, fault and recovery behavior;
- end-to-end latency and energy boundary.

The EIS detector convention Y=2R Re(AB*) must not be silently replaced with an imaginary cross-term. Derive the exact equation from the selected readout circuit and declare normalization.

## 7. Attention and nonlinear-operator constraint — KKA path

For an EIS attention path adopting Tian-style Kramers–Kronig attention (KKA),
there is **no explicit electronic SoftMax operation** in the lowered operator
sequence. Do not insert a conventional transformer SoftMax node, SoftMax
token, electronic normalization stage, or mandatory SoftMax post-op between
photonic interference and downstream consumption. This is an architecture
constraint for the KKA path, not a claim that the generic scheduler itself
implements attention arithmetic.

The KKA operator must carry its own explicit mathematical/operator contract:
operand roles and shapes; amplitude/phase encoding; the specified
amplitude–phase-coupling nonlinearity; interference/readout observable;
normalization or scaling if required by the selected formulation; output
semantics; approximation relation to the chosen reference; and numerical
error/quality criteria. Do not silently substitute conventional
`softmax(QKᵀ/√d)V` semantics for the KKA operator, or claim exact numerical
equivalence merely because both are called attention.

The scheduler remains attention-implementation agnostic. Its Lean protocol
may prove token identity, pairing, epoch association, resource bounds and
completion without introducing a SoftMax event. A generic electronic
post-operation may exist only when independently required by the selected
workload/operator contract; it must not be a default SoftMax stage.

For VRT/REDS4, the fact that Tian's KKA removes explicit SoftMax from its
attention mechanism does **not** establish that replacing VRT attention with
KKA preserves reconstruction quality. That is a separate semantic and
empirical validation obligation: evaluate the complete reconstruction using
the declared REDS4 protocol and report PSNR/SSIM (and any separately declared
perceptual metric). Do not infer video-quality preservation from the local
optical interference equation alone.

## 8. Verification obligations

Separate claims:
- semantic preservation within stated tolerance;
- token correctness: no unintended loss, duplication, cross-activation matching or reordering;
- liveness: no deadlock under stated finite-buffer/resource assumptions;
- safety: no overflow, invalid access or illegal concurrent resource use;
- timing: latency/throughput bounds under stated assumptions;
- numerical correctness: error within operation-level tolerance;
- physical qualification: separately established by measured device/system evidence.

Formal proof, simulation, tests and physical measurement are distinct evidence classes.

## 8. Candidate machine-readable IR sketch

Illustrative schema content, not a frozen API:

```yaml
ir_version: "0.1-draft"
workload:
  id: "named-workload"
  source_commit: "required"
  model_hash: "required"
  input_contract: "required"
operators:
  - id: "op-001"
    kind: "bilinear"
    definition: "explicit mathematical expression required"
    inputs:
      - tensor: "A"
        axes: ["..."]
        shape: ["..."]
        element_type: "..."
        dynamic: true
      - tensor: "B"
        axes: ["..."]
        shape: ["..."]
        element_type: "..."
        dynamic: true
    outputs:
      - tensor: "Y"
        axes: ["..."]
        shape: ["..."]
    dependencies: []
    numerical_contract:
      tolerance: "TBD"
      metric: "TBD"
    mapping:
      resource_class: "unselected"
      placement: "unselected"
      route: "unselected"
streams:
  - id: "stream-001"
    ordering: "TBD"
    multiplicity: "TBD"
    buffer_capacity: "TBD"
    backpressure: "TBD"
evidence:
  provenance: "DERIVED"
  measurements: []
```

## 9. EIS-specific sequence

1. Finish CPU feasibility and attempt actual pinned VRT model capture.
2. Obtain representative GPU G1 runtime/performance baseline separately.
3. Derive G2 from actual operator tensors and dependencies.
4. Identify whether a specific operator has a mathematically defensible optical contract.
5. Compare matrix/block, tree, graph or composed abstractions only if workload semantics support them.
6. Build an iso-quality complete-system ledger.
7. Only then authorize the smallest physical/simulation experiment under source, accounting and budget gates.

## 10. Non-goals

This draft chooses no execution model, interconnect, PIC topology, photonic primitive or vendor. It does not alter Lean proof repair or authorize paid simulation.
