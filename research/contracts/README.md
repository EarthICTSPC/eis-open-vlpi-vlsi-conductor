# EIS Application and Photonic Research Contracts

This directory contains two linked but separately gated research contracts:

1. [EIS-APPLICATION-WORKLOAD-MATRIX-001](EIS-APPLICATION-WORKLOAD-MATRIX-001.md) — establishes what computation each application requires.
2. [EIS-PHOTONIC-EMBODIMENT-MATRIX-001](EIS-PHOTONIC-EMBODIMENT-MATRIX-001.md) — compares which physical embodiment may implement a specified operation.

## Dependency and independence

```text
Application datasets / pinned models
              |
              v
EIS-APPLICATION-WORKLOAD-MATRIX-001
              |
      operation contracts,
      operand schedules,
      numerical/system requirements
              |
              v
EIS-PHOTONIC-EMBODIMENT-MATRIX-001
              |
      MZI / MRR / SOA / hybrid
      transfer-function and system evidence

REDS4 G1 ------------------------------------+
  independent input custody and VRT baseline |
  may supply verified workload evidence -----+
```

REDS4 G1 continues independently. It is one video workload candidate and must not become a prerequisite for image-workload characterization or for reviewing the photonic embodiment families. Equally, these two research contracts do not claim that REDS4 has run or that any photonic candidate has been validated.

## First review sequence

1. Review contract scope, field definitions, provenance tags, and acceptance gates.
2. Pin the Tian image-task source data/model/configuration before attempting EIS reproduction.
3. Continue REDS4 G1 input custody and obtain the actual execution environment independently.
4. Extract the VRT operation graph and operand schedule only from the pinned implementation.
5. Define one common mathematical transfer-function contract for the first candidate operation.
6. Compare MZI, MRR, and SOA-assisted candidates against that same operation and workload-derived operating point.
7. Do not authorize paid simulation, claim physical qualification, freeze I/O counts, or select a tapeout embodiment through these draft contracts.

## Status

Both contracts are `DRAFT v0.1.0`. No machine-readable schema, automated gate, candidate simulation, or physical measurement is claimed by this initial document set.
