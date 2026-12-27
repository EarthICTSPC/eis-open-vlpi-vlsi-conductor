# EIS Photonics 301 — PIC Design and Verification

**Level:** upper-intermediate engineering  
**Central question:** How does an optical-device model become a technology-aware, connected, verifiable photonic integrated circuit?

## Prerequisites

EIS Photonics 101 and 201; basic programming and version-control skills; introductory circuit or systems concepts.

## Learning objectives

A learner completing this module should be able to distinguish component models, circuit netlists, physical layouts, and extracted connectivity; read PDK permitted-use documentation; define ports/orientations/connectivity; construct a small MZI layout; run and interpret geometry checks; compare intended and extracted connectivity; and package a reproducible result.

## Module sequence

### 301.1 — Component to circuit
Waveguides, bends, crossings, couplers, phase shifters, and detectors as connected components; port naming, direction, orientation, coordinates; netlist semantics versus a drawing.

**Exercise:** Create a technology-neutral MZI netlist with declared input/output ports and two arms.

### 301.2 — PDK and technology context
Process layers, layer purposes, design rules, component libraries, technology files, version identity, and license/redistribution boundaries.

**Exercise:** Declare an authorized open teaching PDK. If none is available, use an explicitly synthetic geometry abstraction.

### 301.3 — Layout
Cell hierarchy, instances, transforms, routes, pins, labels, database units, KLayout, SiEPIC where supported, and GDSII/OASIS as exchange formats—not proof of correct connectivity.

**Exercise:** Lay out the MZI and export a permitted artifact.

### 301.4 — Verification
Geometry/DRC, intended versus extracted netlist, pin/endpoint identity, independent inspection, reproducibility, and what DRC does not prove.

**Exercise:** Extract or independently reconstruct connectivity and compare it with the intended netlist.

## Required evidence

- technology/PDK identity and permitted-use statement;
- tool versions and runtime;
- source netlist and port map;
- layout source and permitted exported artifact;
- DRC output and scope;
- extracted connectivity and comparison report;
- exact reproduction commands and unresolved issues.

## Assessment rubric

| Criterion | Pass condition |
|---|---|
| Technology identity | PDK/technology and version recorded; license boundary respected |
| Connectivity | Every intended port and connection has explicit identity |
| Layout | Artifact opens in declared toolchain |
| Geometry | Checks run and limitations stated |
| Extraction | Extracted or independently reconstructed connectivity is available |
| Equivalence | Intended and extracted connectivity agree, or mismatch is reported |
| Reproducibility | Another learner can reproduce and inspect the outputs |

A screenshot is not a layout artifact. A layout file is not extracted-netlist equivalence. DRC pass is not proof of functional correctness, fabrication, or measured performance.

Use [EIS-PHOTONICS-MZI-PROJECT-001](EIS-PHOTONICS-MZI-PROJECT-001.md) as the canonical project contract.
