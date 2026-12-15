# EIS-DATAFLOW-TAXONOMY-001

**Status:** Literature-grounded taxonomy draft; no architecture selected.  
**Date:** 2026-12-14

## 1. Four concepts to keep separate

1. Computation graph: which mathematical operations depend on which values.
2. Execution semantics: when an operation is enabled and what token/stream conditions cause it to execute.
3. Interconnection topology: which physical resources can communicate and by what paths.
4. Compiler mapping: how graph operations and communication are assigned to finite resources and time.

A shuffle-exchange network is a topology. Tagged-token dataflow is an execution model. A systolic array combines a regular topology with a pipelined execution discipline.

## 2. Historical foundations

### Shuffle-exchange and perfect shuffle
A perfect-shuffle network permutes processor/data positions through a regular interconnection pattern. Shuffle-exchange networks combine shuffle and exchange connectivity. These are communication structures, not by themselves a definition of operation firing.

### Cube-connected cycles
Preparata and Vuillemin, “The Cube-Connected Cycles: A Versatile Network for Parallel Computation,” Communications of the ACM 24(5), 1981, DOI 10.1145/358645.358660. CCC replaces each hypercube vertex with a cycle of processors. The paper presents parallelism and pipelining as a way to emulate cube-connected and shuffle-exchange machines in a more compact structure. CCC is not synonymous with shuffle-exchange.

### Systolic arrays
Kung, “Why Systolic Architectures?” Computer 15(1), 1982. Systolic systems use interconnected simple cells; data moves in pipelined fashion, often through regular local connections, with external communication concentrated at boundary cells. Data reuse and concurrency are central. Systolic execution is commonly clocked and scheduled; it is not fully asynchronous tagged-token firing.

### Static dataflow
In classical static dataflow, graph arcs have restricted token capacity, often one token. A node fires when input-token and output-capacity conditions are satisfied. Acknowledgement/availability mechanisms constrain reuse and prevent overwriting. Exact firing rules vary by machine and formal model; cite the specific model.

### Dynamic tagged-token dataflow
Tokens carry values and tags/context identifiers. An operation becomes eligible when required operands with matching activation/context tags are present. Multiple activations can coexist without mixing tokens. Finite token stores, functional units and communication buffers matter: an ideal unbounded-queue graph can be live while a bounded implementation deadlocks.

## 3. Modern taxonomy: independent axes

| Axis | Alternatives | Engineering question |
|---|---|---|
| Execution trigger | Static schedule; clocked pipeline; token/data-triggered; event-driven | What enables an operation? |
| Temporal mode | Batch; streaming; iterative/recurrent; bounded real-time | What are latency and throughput guarantees? |
| Placement | Fixed spatial; statically placed; runtime allocated; reconfigurable | Who chooses where an operation executes? |
| Communication | Nearest-neighbor; routed NoC; explicit stream; multicast; shared memory | How do values reach consumers? |
| Buffering | Registers; bounded FIFO; credits; local SRAM; abstract unbounded channels | What happens when a consumer stalls? |
| Graph shape | Regular grid; tree; mesh; arbitrary graph; hierarchical | Is topology imposed by workload or implementation? |
| Scheduling | Global/static; local; distributed; token-triggered; hybrid | What coordination is required? |
| Compilation | Fusion; partition; schedule; place; route; allocate; verify | What is automated? |

Do not classify a system with one adjective if its execution, communication and placement mechanisms differ.

## 4. Modern exemplars for study

**Klotski v2 (2025).** DNN orchestration for dataflow accelerators. It partitions a model into micro-operations, formulates scheduling and mapping, decouples scheduling from mapping, and uses a Hilbert-curve heuristic. Reported results are specific to its workloads, baselines and simulator.

**SPADA (2025).** A language/compiler for spatial dataflow architectures such as Cerebras WSE. It exposes data placement, streams and asynchronous operations, and addresses routing correctness, races and deadlocks. Its multi-level lowering is relevant to EIS.

**Dato (2025).** A task-based programming model with explicit stream and sharding types. It maps tasks virtually onto a spatial fabric, then produces a physical mapping under hardware constraints. Authors report results on AMD Ryzen AI NPU and Alveo FPGA; numbers are author-reported and platform-specific.

These examples show modern dataflow work increasingly treats communication, sharding, scheduling, mapping and correctness as first-class compiler problems.

## 5. EIS working definitions

- Spatial dataflow: operations/resources are spatially placed; communication paths and data placement are part of the compiled implementation.
- Asynchronous dataflow: an operation is enabled by operand/control availability rather than a global lockstep schedule. This does not mean every internal circuit is unclocked.
- Static-scheduled dataflow: compiler/controller determines operation, time and resource schedule before execution, potentially with runtime flow control.
- Streaming dataflow: values move through persistent stages/channels with defined ordering, rate, buffering and backpressure.
- Reconfigurable dataflow: placement, routing, resource assignment or operator structure can change between configurations or at runtime.
- Systolic dataflow: regular, typically clocked, pipelined movement and reuse across processing elements.
- Tagged-token dataflow: dynamic activations are distinguished by tags so independent instances can execute concurrently.

Labels may coexist in one system.

## 6. EIS open questions

1. Should EIS expose a dataflow graph, typed streams, or both?
2. Which properties must be static for reproducibility, and which may be dynamic?
3. How are stream identity, frame/window identity, token multiplicity and ordering represented?
4. How are finite buffers and backpressure modeled across VLSI–VLPI boundaries?
5. Which operations are eligible for optical execution, and what is the explicit operator contract?
6. How are calibration state, optical reconfiguration and detector readiness represented as dependencies?
7. What deadlock/race/loss/duplication properties can be proved before implementation?

## 7. Sources

1. F. P. Preparata and J. Vuillemin, “The Cube-Connected Cycles: A Versatile Network for Parallel Computation,” CACM 24(5), 1981. DOI: 10.1145/358645.358660. https://doi.org/10.1145/358645.358660
2. H. T. Kung, “Why Systolic Architectures?” Computer 15(1), 1982. https://www.eecs.harvard.edu/~htk/publication/1982-kung-why-systolic-architecture.pdf
3. D. P. Misunas, A Computer Architecture for Data-flow Computation, MIT-LCS-TM-100, 1978. https://dspace.mit.edu/handle/1721.1/148928
4. K. R. Traub, A Compiler for the MIT Tagged-token Dataflow Architecture, MIT-LCS-TR-370, 1986. https://dspace.mit.edu/handle/1721.1/149638
5. D. E. Culler, Resource Management for the Tagged Token Dataflow Architecture, MIT-LCS-TR-332, 1985. https://dspace.mit.edu/handle/1721.1/149603
6. A. Arvind and R. S. Nikhil, “Executing a Program on the MIT Tagged-Token Dataflow Architecture,” IEEE Transactions on Computers, 1990. DOI: 10.1109/12.48862.
7. “Klotski v2: Improved DNN Model Orchestration Framework for Dataflow Architecture Accelerators,” IEEE TCAD 44(3), 2025. DOI: 10.1109/TCAD.2024.3446858.
8. L. Gianinazzi, T. Ben-Nun and T. Hoefler, “SPADA: A Spatial Dataflow Architecture Programming Language,” arXiv:2511.09447, 2025. https://arxiv.org/abs/2511.09447
9. S. Fang et al., “Dato: A Task-Based Programming Model for Dataflow Accelerators,” arXiv:2509.06794, 2025. https://arxiv.org/abs/2509.06794

## 8. Evidence cautions

Bibliographic and abstract-level claims are SOURCE_REPORTED; EIS definitions and proposed categories are DERIVED working definitions. Read full papers before using detailed mechanisms or reported results to justify design decisions. No performance claim here is an EIS measurement.
