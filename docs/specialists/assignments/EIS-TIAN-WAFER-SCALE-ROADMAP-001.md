# EIS-TIAN-WAFER-SCALE-ROADMAP-001
## Research assignment: tile-to-wafer integration and packaging roadmap

**Status:** DRAFT / NOT DISPATCHED. Roadmap and interface research only; no fabrication authority.

### Question
What package, interposer and tile interfaces should EIS define now so Tian KKA can scale from test-bench die to replicated tiles and, if justified, wafer-scale integration without locking into an unverified process?

### Roadmap hypothesis to evaluate
- T0: PTC-style test-bench demonstration.
- T1: modular, independently testable SOI KKA tile.
- T2: multi-tile package with serviceable optical/electrical interfaces.
- T3: wafer-scale optical interposer for distribution, chiplet attachment, reference routing and high-density links.
- T4: wafer-scale KKA compute fabric.
- T5: multiple wafer-scale assemblies.

This is a planning hypothesis, not a committed sequence or proof of feasibility. A reported 1-to-100 equal-power wafer-scale optical distribution result is relevant to T3; it does not establish T4 KKA compute, phase fidelity, detector integration or system yield.

### Work packages
1. Define T1 tile boundaries: optical inputs/outputs, reference, electrical power/control, thermal zones, monitoring and mechanical datum.
2. Specify a calibration spine: source power, reference phase, arm balance, detector response, temperature, heater voltage/current and output observability.
3. Compare fiber attach, fiber arrays, edge/grating coupling, optical interposer and hybrid SOI/SiN distribution.
4. Evaluate 2.5D/3D assembly, electrical chiplets, thermal path, CTE/warpage, repairability and test access.
5. Model optical loss, phase stability, thermal cross-talk, alignment tolerance, yield and accumulated noise/back-reflections.
6. Define tile-to-tile protocol and optical/electrical interface contracts supporting replacement and requalification.

### Required outputs
- T0–T5 roadmap with evidence gates and go/no-go criteria.
- T1 tile interface-control document.
- Package cross-sections and floorplan candidates.
- Optical/electrical/thermal/mechanical budget tables.
- Test, calibration, repair and requalification plan.
- Source register for interposer/package precedents, with exact bibliographic identity and measured conditions.

### Acceptance criteria
- T3 distribution evidence is not conflated with KKA compute evidence.
- No unverified process capability or tolerance is treated as a design rule.
- Every interface has observability, testability and replacement implications.
- No wafer-scale-ready claim without system-level loss, thermal, yield and test evidence.
- No foundry engagement, paid service, procurement or fabrication is initiated.
