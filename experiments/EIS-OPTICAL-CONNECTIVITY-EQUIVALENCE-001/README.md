# EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001

**Status:** v0.3 geometric-corridor milestone preserved; component-port semantics gate implemented on a separate branch and awaiting CI evidence.

## Baseline preservation

The v0.3 geometric-corridor milestone is preserved at commit `29923a1892238eb7366f3b43ddbb0c51451a4709` on `feat/eis-physical-layout-optimizer-001`. This component-port experiment is developed on `feat/eis-component-port-semantics-001`; it does not rewrite that baseline.

## Purpose

Check the eight directed logical edges against explicit GDS corridors and against a separate, machine-readable manifest of named component ports. The new gate is intended to reject wrong-port connections, displaced ports, disconnected edge endpoints, and inconsistent port orientations.

## Evidence artifacts

- `physical_endpoint_mapping.json`: v0.3 edge identities, endpoint coordinates, and corridor widths.
- `component_port_manifest.json`: named ports grouped by instance, with center coordinates, outward orientation, component type, and declared placeholder bounds.
- `component_port_semantics.py`: deterministic validator for port identity, center-to-edge endpoint equality, boundary membership, and orientation.
- `test_component_port_semantics.py`: positive test plus four adversarial mutations.
- `build_decomposed_mzi.py`: validates the port manifest before generating the five-instance GDS fixture.
- `verify_connectivity_klayout.py`: independently checks corridor coverage and labels in KLayout, and records the port-manifest validation result.
- `test_connectivity_equivalence.py`: validates report hashes, corridor results, port semantics, and claim boundaries.

## Component-port acceptance checks

1. Every edge endpoint resolves to exactly one declared `instance.port` identity.
2. The edge endpoint coordinate exactly matches that named port center.
3. Where a component bounding box is declared, the port center lies on its boundary.
4. The source port outward orientation aligns with directed edge travel; the target port outward orientation opposes it.
5. KLayout confirms the GDS label coordinates and full corridor coverage as in v0.3.
6. Adversarial tests must reject a swapped port identity, a displaced port, a disconnected mapped endpoint, and a reversed port orientation.

The port manifest is separate from the edge mapping: the mapping states which ports are connected, while the manifest states what each named port physically means in this fixture.

## Important limitation

This is a **component-port declaration and geometry-consistency test**, not optical-device verification. The splitter and combiner remain rectangular placeholders; the phase-shifter body remains a placeholder without heater/electro-optic modeling. A declared port and orientation are machine-checked data, not proof that the placeholder implements the corresponding optical function.

A green result supports this bounded statement: **the eight mapped straight corridors are present in the exported GDS; their endpoint labels match the declared coordinates; and the directed edge endpoints agree with named component-port declarations, declared component boundaries, and port orientations.**

It does not establish internal MMI behavior, optical splitting/combining ratios, phase shift, optical performance, DRC/LVS, process compliance, bend/spacing qualification, Tian reproduction, or foundry qualification. No PhotonForge comparison, cloud solver, paid service, or FlexCredits use is included.
