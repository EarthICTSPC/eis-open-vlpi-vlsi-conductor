# EIS-TIAN-KKA-FABRIC-001
## Research assignment: candidate topologies for a massively parallel Tian KKA fabric

**Status:** DRAFT / NOT DISPATCHED. Comparative architecture research only; no final topology selection.

### Question
Which interconnect and floorplan topology supports scalable KKA compute while minimizing total system cost—not merely maximizing optical compute element density?

### Candidate topologies
1. 2D mesh.
2. Hierarchical star/tree with local distribution and aggregation.
3. Ring or torus.
4. Head-oriented hierarchical fabric.
5. Hybrid topology with local short-reach optical links and higher-level distribution/aggregation.

### Fabric regions
- Optical source and distribution.
- KKA compute tiles.
- Optical aggregation and balanced detection.
- Electronic control, memory and KV-cache interfaces.

### Work packages
1. Define traffic and operand movement for KKA attention, MVM/MMM, prefill and decode.
2. Model source/reference distribution, operand routing, fan-out/fan-in and result aggregation.
3. Compare path length, optical loss, crossings, splitters, couplers, detector count, routing area and calibration burden.
4. Include electrical control wiring, heater drivers, detector/readout, memory and power delivery.
5. Model thermal zoning, phase drift, cross-talk, back-reflections, scattering and fault isolation.
6. Evaluate tile, package, interposer, wafer and multi-wafer hierarchy.
7. Evaluate reconfigurability, degraded-mode operation, tile replacement and yield/repair.
8. Compare floorplans using total occupied area and end-to-end metrics.

### Required outputs
- Topology comparison with explicit assumptions.
- At least three annotated floorplans at tile/package/interposer scales.
- Link and loss budgets; optical/electrical/thermal area breakdown.
- Scheduling and traffic model.
- Calibration, observability, fault isolation and repair analysis.
- Sensitivity analysis and unresolved questions.

### Acceptance criteria
- Do not optimize only matrix/MZI density or peak optical operation rate.
- Include optical, electrical, thermal, memory and package overhead.
- Compare equivalent workloads and accuracy targets.
- State where a topology wins, loses or remains indeterminate.
- No preferred fabric until independent review and reproducible evidence support it.
