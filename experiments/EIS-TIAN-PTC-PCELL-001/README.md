# EIS-TIAN-PTC-PCELL-001 — research-reference MZI PCell

**Status:** experimental reference scaffold; not a Tian chip reproduction and not fabrication-ready.

This contribution provides a headless, parameterized optical MZI cell using a 1×2 MMI splitter and a 2×2 MMI combiner. The PCell is built with gdsfactory and is intended to become a reusable example for the gds_fdtd / BeamZ community.

## Current acceptance

- **PCell GDS round-trip:** passed in GitHub Actions run #3.
- **Source audit:** main article and 38-page Supporting Information reviewed; see [SOURCE_AUDIT.md](SOURCE_AUDIT.md).
- **Logical topology metadata:** source-reported counts and functional relationships are represented in `parameters.yaml`.
- **Logical topology CI gate:** added; awaiting GitHub Actions result.
- **Physical geometry reconstruction:** not accepted; exact MMI dimensions, route geometry, heater placement, electrical layers, and port coordinates remain unknown.

## Scope

- Construct an optical MZI PCell with explicit optical ports.
- Attach source/provenance metadata for the Tian reference.
- Export GDS, reopen it, and verify non-empty geometry and port presence in CI.
- Validate source-reported topology metadata without converting it into invented geometry.
- Keep this milestone free of FDTD execution, GPU use, cloud calls, and FlexCredits.

## Evidence boundary

The parameter manifest separates:
- `SOURCE_REPORTED`: values and topology explicitly attributed to Tian et al.
- `DERIVED`: direct unit conversions from source-reported values.
- `ASSUMED_SCAFFOLD`: generic dimensions used only to exercise the PCell API and geometry pipeline.
- `UNKNOWN`: details not established by the source material currently captured in this package.

The generic gdsfactory scaffold dimensions are **not** represented as Tian dimensions. The published 450 nm × 220 nm SOI cross-section is recorded as source-reported metadata, but no claim is made that this generic-PDK GDS layer stack reproduces the paper's process.

Heater dimensions and control count are recorded as reference metadata only. This milestone does not draw TiN heater polygons, electrical pads, or metal routing because a complete layer map, heater placement, routing geometry, and foundry design rules have not been established from source evidence.

## Run locally

```bash
python -m pip install "gdsfactory==9.45.0" "PyYAML>=6,<7"
python experiments/EIS-TIAN-PTC-PCELL-001/validate_topology.py
python experiments/EIS-TIAN-PTC-PCELL-001/test_pcell.py
```

The topology validator checks arithmetic and documented functional relationships only. It intentionally does not create a routed netlist or infer port identities. The PCell test writes a temporary GDS, reopens it through gdsfactory, and checks geometry and optical ports.

## Sources

Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025). DOI: [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7).

Supporting Information: [download PDF](https://static-content.springer.com/esm/art:10.1186%2Fs43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf).

## Deliberately out of scope

- Exact reconstruction of the published chip geometry.
- Foundry PDK mapping or process qualification.
- Heater/electrical physical layout.
- Full routed 10×1 array geometry and port mapping.
- FDTD or paid/cloud simulation.
- Claims of numerical agreement with Tian's reported results.

Next gate after logical-topology CI: source-grounded connectivity validation only when an authoritative port map is available. Until then, retain the routed connectivity graph as UNKNOWN.
