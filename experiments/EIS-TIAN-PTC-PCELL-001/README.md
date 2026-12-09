# EIS-TIAN-PTC-PCELL-001 — research-reference MZI PCell

**Status:** experimental reference scaffold; not a Tian chip reproduction and not fabrication-ready.

This first milestone contributes a headless, parameterized optical MZI cell using a 1×2 MMI splitter and a 2×2 MMI combiner. The PCell is built with gdsfactory and is intended to become a reusable example for the gds_fdtd / BeamZ community.

## Scope

- Construct an optical MZI PCell with explicit optical ports.
- Attach source/provenance metadata for the Tian reference.
- Export GDS, reopen it, and verify non-empty geometry and port presence in CI.
- Keep the first CI gate free of FDTD execution, GPU use, cloud calls, and FlexCredits.

## Evidence boundary

The parameter manifest separates:
- `SOURCE_REPORTED`: values and topology explicitly attributed to Tian et al.
- `ASSUMED_SCAFFOLD`: generic dimensions used only to exercise the PCell API and geometry pipeline.
- `UNKNOWN`: details not established by the source material currently captured in this package.

The generic gdsfactory scaffold dimensions are **not** represented as Tian dimensions. The published 450 nm × 220 nm SOI cross-section is recorded as source-reported metadata, but no claim is made that this generic-PDK GDS layer stack reproduces the paper's process.

Heater dimensions and control count are recorded as reference metadata only. This milestone does not draw TiN heater polygons, electrical pads, or metal routing because a complete layer map, heater placement, routing geometry, and foundry design rules have not been established from source evidence.

## Run locally

```bash
python -m pip install "gdsfactory==9.45.0" "PyYAML>=6,<7"
python experiments/EIS-TIAN-PTC-PCELL-001/test_pcell.py
```

The test writes a temporary GDS, reopens it through gdsfactory, and checks geometry and optical ports.

## Source

Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025). DOI: [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7).

## Deliberately out of scope

- Exact reconstruction of the published chip geometry.
- Foundry PDK mapping or process qualification.
- Heater/electrical physical layout.
- Full 10×1 array routing and port mapping.
- FDTD or paid/cloud simulation.
- Claims of numerical agreement with Tian's reported results.

Next milestone: source audit of MMI geometry, phase-shifter placement, electrical routing, and port mapping before extending this PCell into a 10×1 assembly.
