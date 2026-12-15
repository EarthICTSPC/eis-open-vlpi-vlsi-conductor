# EIS-DATAFLOW-SEMANTICS-LOWERING-001

**Status:** Research charter; no architecture selected.  
**Date:** 2026-12-14  
**Owner:** Earth ICT, SPC (EIS)

## Purpose

Establish dataflow semantics and compiler lowering as a distinct EIS research workstream. The goal is to understand how a workload graph becomes a correctly scheduled, mapped, routed, buffered, and verified heterogeneous implementation containing electronic and potentially photonic compute resources.

## Central research question

What changes when optical interference is treated as a computational resource inside a dataflow system, and what semantics, compiler transformations, interface contracts, and evidence are required to make that system correct and useful?

## Historical framing

Recover, but do not conflate:
- shuffle-exchange and perfect-shuffle interconnection networks;
- Preparata and Vuillemin's cube-connected cycles (CCC), which combine parallelism and pipelining and can emulate cube-connected and shuffle-exchange networks;
- systolic arrays, where regular local communication and pipelined computation move data through processing elements;
- classical static and dynamic dataflow execution, including token availability, matching, tags, and firing rules.

A network topology is not an execution semantics. A systolic schedule is not the same as dynamic token-triggered firing.

## Work packages

### WP1 — Historical foundations
Recover primary sources and define terms for shuffle-exchange/perfect shuffle, CCC, systolic computation, static dataflow, dynamic tagged-token dataflow, and dataflow compiler/resource-management problems. Deliver an annotated primary-source bibliography and comparison matrix.

### WP2 — Modern taxonomy
Classify systems along independent axes:
1. execution trigger: static schedule, clocked pipeline, token/data-triggered, event-driven;
2. graph structure: regular grid, mesh, tree, general graph, hierarchical fabric;
3. communication: nearest-neighbor, routed NoC, multicast/broadcast, explicit streams, shared memory;
4. resource allocation: static placement, runtime placement, reconfigurable placement;
5. buffering: bounded FIFO, credits/backpressure, local SRAM, abstract unbounded channels;
6. temporal behavior: batch, pipelined stream, iterative/recurrent, real-time bounded latency;
7. compilation: fusion, partitioning, scheduling, placement, routing, buffer allocation, verification.

Deliver a taxonomy with definitions, exemplars, limitations, and citations.

### WP3 — Compiler orchestration and lowering
Specify a workload-to-implementation pipeline: import/normalize; preserve tensor semantics; dependency analysis; partition; schedule; allocate compute/memory/buffers; place and route; verify; emit virtual netlist/constraints; collect reproducible execution and energy evidence.

Deliver an EIS lowering contract and machine-readable intermediate representation proposal. Do not commit to a physical topology.

### WP4 — VRT/REDS4 application
Apply the taxonomy only after actual G1 runtime evidence exists. Source-derived tensor shapes are not measured traces.
- G1a: CPU diagnostic feasibility and actual pinned-model capture, if successful.
- G1b: representative GPU execution/performance baseline.
- G2: measured operator/operand schedule, including dependencies, dimensions, reuse, buffering and non-photonic operations.

CPU diagnostic evidence is not a GPU performance baseline.

### WP5 — Heterogeneous optical/electronic extension
Define candidate optical operator inputs/outputs, precision, complex-field encoding, modulation, timing, interference observable, detector/readout, buffering, backpressure, synchronization, calibration, error envelope, and remaining electronic work.

Compare matrix/block, tree reduction/aggregation, graph interaction, or compositions only when supported by workload semantics. Keep computational topology distinct from optical fan-out/distribution infrastructure.

## Acceptance criteria

- Historical terms are sourced to primary or authoritative references.
- Taxonomy axes classify hybrid systems without category errors.
- Lowering stages have explicit inputs, outputs, invariants and failure conditions.
- Token/stream identity, ordering, multiplicity, backpressure, finite capacity and firing conditions are explicit.
- Correctness checks address deadlock, race, data loss/duplication, ordering and capacity.
- Optical contracts include E/O and O/E boundary work, control and buffering.
- VRT application uses measured G1 evidence before architecture-specific mapping.
- No topology or photonic advantage is selected by this charter.

## KKA / no-electronic-SoftMax architecture rule

For an EIS attention operator that adopts Tian-style Kramers–Kronig attention
(KKA), the lowered path contains **no explicit electronic SoftMax operation**.
The Conductor must not synthesize a conventional SoftMax node, SoftMax token,
or mandatory electronic SoftMax post-op into that path. The optical KKA
operator is a distinct mathematical operator whose amplitude–phase coupling,
interference/readout, output semantics and approximation relation must be
specified explicitly. Do not assume exact equivalence to conventional
SoftMax attention.

This rule does not make the generic scheduler responsible for attention
arithmetic: Lean scheduler proofs govern operand identity, matching, epoch,
credits, occupancy and completion, not SoftMax or KKA numerical behavior.
Generic post-ops remain workload-contract driven and must not silently
reintroduce SoftMax. Any VRT/REDS4 replacement of conventional attention by
KKA requires separate end-to-end reconstruction-quality validation; removal
of SoftMax alone is not evidence of preserved PSNR/SSIM.

## Evidence discipline

Use EIS tags: SOURCE_REPORTED, ASSUMED, DERIVED, FORMALLY_PROVED, SIMULATED, MEASURED, QUALIFIED, UNKNOWN. Literature results are not EIS measurements. Compiler success is not physical correctness. Simulation is not physical qualification.

## Non-goals

No physical topology selection; no claim that optical interference eliminates the von Neumann system; no six-frame-to-six-path mapping; no changes to Lean PR #115; no paid Tidy3D/FlexCompute experiment authorization; no GUI-based VLPI/VLSI workflow.

## Initial position

The candidate EIS contribution is a compiler-governed heterogeneous dataflow system in which electronic and photonic operators have explicit semantics and can be lowered into a constrained implementation with verifiable scheduling and measurable system boundaries. This is a research hypothesis, not a performance claim.
