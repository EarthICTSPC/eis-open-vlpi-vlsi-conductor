# EIS-DATAFLOW-READING-REGISTER-001

**Status:** Initial reading register; abstract-level triage.  
**Date:** 2026-12-14

## Priority 1 — Historical foundations

| Work | Why read it | Reference |
|---|---|---|
| Preparata & Vuillemin, “The Cube-Connected Cycles: A Versatile Network for Parallel Computation” (1981) | CCC topology, shuffle-exchange/hypercube emulation, VLSI layout | DOI: 10.1145/358645.358660 |
| Kung, “Why Systolic Architectures?” (1982) | Data reuse, local communication, pipelined spatial execution | https://www.eecs.harvard.edu/~htk/publication/1982-kung-why-systolic-architecture.pdf |
| Misunas, “A Computer Architecture for Data-flow Computation” (1978) | Early MIT dataflow architecture and graph execution | https://dspace.mit.edu/handle/1721.1/148928 |
| Culler, “Resource Management for the Tagged Token Dataflow Architecture” (1985) | Resource allocation and token-management constraints | https://dspace.mit.edu/handle/1721.1/149603 |
| Traub, “A Compiler for the MIT Tagged-token Dataflow Architecture” (1986) | Compiler from Id Nouveau to tagged-token machine | https://dspace.mit.edu/handle/1721.1/149638 |
| Arvind & Nikhil, “Executing a Program on the MIT Tagged-Token Dataflow Architecture” (1990) | Integrated architecture/compiler execution account | DOI: 10.1109/12.48862 |

## Priority 2 — Modern compiler/lowering

| Work | Why read it | Reference |
|---|---|---|
| Klotski v2, IEEE TCAD 44(3), 2025 | DNN partition into micro-ops, scheduling, mapping, NoC cost | DOI: 10.1109/TCAD.2024.3446858 |
| Gianinazzi, Ben-Nun & Hoefler, “SPADA” (2025) | Spatial dataflow language, streams, asynchronous semantics, route correctness and deadlocks | https://arxiv.org/abs/2511.09447 |
| Fang et al., “Dato” (2025) | Typed streams/sharding, virtual then physical mapping | https://arxiv.org/abs/2509.06794 |

## Reading protocol

For each source, record exact metadata/version; model of computation and firing/enable semantics; topology assumptions; token/stream identity and ordering; buffer assumptions and finite-resource handling; compiler stages and optimization objectives; correctness guarantees and exclusions; measured hardware versus simulation; workloads, baselines and limitations; EIS implications separated into SOURCE_REPORTED, DERIVED, ASSUMED and UNKNOWN.

Do not copy abstract-level performance claims into an EIS design justification without reading the full paper and identifying the experiment boundary.

## Initial observations

- Preparata–Vuillemin CCC is related to shuffle-exchange through emulation; it is not synonymous with shuffle-exchange.
- Systolic arrays are spatially pipelined architectures, not necessarily asynchronous tagged-token machines.
- Classical dataflow semantics and physical network topology are independent design dimensions.
- Modern SPADA and Dato make communication and mapping explicit in the programming model.
- Klotski v2 addresses partition/schedule/map orchestration for DNN accelerator fabrics.

## Follow-up source recovery

Acquire full text where legally accessible and add page-level notes for CCC's interconnection and emulation; Kung's systolic design criteria; static/dynamic firing rules; tagged-token matching and resource management; SPADA IR and proof obligations; Dato virtual/physical mapping boundary; Klotski objective functions, constraints, baselines and runtime cost.

This register is triage, not a completed literature review.
