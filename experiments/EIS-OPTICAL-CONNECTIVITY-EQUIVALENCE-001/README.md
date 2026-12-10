# EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001

**Status:** Per-edge geometric corridor verification implemented; optical-device and component-port semantics remain unqualified.

## Purpose

Compare the eight declared Lean logical edges with explicit geometric corridors in an exported, decomposed MZI connectivity fixture. The original monolithic generic MZI remains a discovery diagnostic and correctly reports insufficient physical endpoint identity.

## Evidence artifacts

- `physical_endpoint_mapping.json`: v0.3 mapping with eight directed edges, endpoint coordinates, and corridor widths.
- `build_decomposed_mzi.py`: builds five explicit geometric placeholders and the eight corridors from that mapping.
- `verify_connectivity_klayout.py`: independently reads the exported GDS in KLayout and checks each corridor against optical-layer geometry.
- `test_connectivity_equivalence.py`: validates the generated report and its evidence/claim boundaries.

## Per-edge acceptance checks

For each of the eight mapped edges, KLayout checks:

1. Both endpoint labels exist exactly once.
2. Each label coordinate exactly matches the declared endpoint coordinate after conversion to GDS database units.
3. The full declared straight-edge corridor, at its specified width, is covered by optical-layer geometry in the exported GDS.
4. No expected endpoint labels are missing, duplicated, or unexpected.

The verifier does not infer endpoint identity from a label count. The report records each edge's own corridor coverage and uncovered area.

## Important limitation

The geometry fixture currently uses one merged optical geometry region. Therefore a global connected-component index cannot distinguish the eight logical edges and is not used as the acceptance test. The per-edge corridor check is stronger evidence for the declared straight segments, but it still does not prove that each label corresponds to the intended internal component port or that a splitter/combiner has correct optical behavior.

The splitter and combiner bodies are rectangular placeholders; the phase-shifter body is also a placeholder without heater/electro-optic modeling. This is not a physically complete MZI.

## Claim boundaries

A green CI result supports only this statement: **KLayout independently confirmed that all eight mapped straight-edge corridors are covered by optical-layer geometry and that all 16 endpoint labels match their declared coordinates in the exported GDS.**

It does not establish component-internal port semantics, optical MMI function, phase shift, optical performance, DRC/LVS, bend-radius/spacing qualification, process compliance, Tian reproduction, or foundry qualification. No PhotonForge comparison, cloud solver, paid service, or FlexCredits use is included in this gate.
