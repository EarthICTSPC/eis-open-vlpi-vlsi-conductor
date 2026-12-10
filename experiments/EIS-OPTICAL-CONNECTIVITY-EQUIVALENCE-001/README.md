# EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001

**Status:** v0.3 corridor baseline and declaration-level port-semantics milestone are preserved. This branch adds an independent hierarchical-GDS component-port-binding gate; CI evidence is pending.

## Baseline preservation

- v0.3 geometric-corridor baseline: `29923a1892238eb7366f3b43ddbb0c51451a4709` on `feat/eis-physical-layout-optimizer-001`.
- Declaration-level component-port milestone: `60c176b0a85538f09d7849677d1425aea960bb9b` on `feat/eis-component-port-semantics-001`.
- This GDS-binding experiment is developed on `feat/eis-gds-component-port-binding-001`; it does not rewrite either baseline.

## Purpose

Move beyond checking a manifest against edge coordinates. Each declared component is now a distinct child cell referenced by the top-level GDS cell. Each component cell carries its own port-label text and port-marker polygons. KLayout independently reads the hierarchy and checks the actual GDS objects against the manifest.

## Evidence artifacts

- `physical_endpoint_mapping.json`: eight directed edges, endpoint coordinates, and corridor widths.
- `component_port_manifest.json`: component instance identity, GDS child-cell name, component bounds, port centers, orientations, and dedicated GDS layers.
- `build_decomposed_mzi.py`: creates six top-level child-cell references (top I/O plus five MZI components), component-local port labels and marker polygons, and top-level edge corridors.
- `verify_connectivity_klayout.py`: independently inspects actual GDS child references, port labels, marker polygons, transformed port centers/orientations, component geometry bounds, edge labels, and corridor coverage.
- `mutate_component_gds_klayout.py`: creates actual GDS defects by deleting a component-local port marker or port label.
- `test_gds_mutation_reports.py`: requires the independent verifier to reject both mutated GDS files.
- `test_connectivity_equivalence.py`: validates the unmodified GDS evidence report and its claim boundary.

## Acceptance checks

1. Every manifest component resolves to exactly one actual top-level GDS child-cell reference; missing, duplicate, and unexpected cells fail.
2. Each child cell contains exactly the declared physical port labels and marker polygons.
3. Component-local port labels and marker centers match the declared local port centers.
4. Applying the actual GDS instance transform yields the declared global port centers and outward orientations.
5. Where a component bounding box is declared, the transformed optical geometry bounds match the manifest.
6. KLayout independently confirms the eight mapped corridors and their top-level endpoint labels.
7. Two adversarial GDS mutations—deleting a port marker and deleting a port label—must be rejected by the same KLayout verifier.

## Important limitation

This is a **hierarchical GDS geometry-to-declaration binding test**, not optical-device verification. Splitter and combiner bodies remain rectangular placeholders; the phase-shifter body remains a placeholder without heater/electro-optic modeling. Port marker polygons and text establish traceable physical geometry in the GDS, but do not establish that the placeholder implements the declared optical function.

A green result supports this bounded statement: **the exported GDS contains the expected component child cells; their port labels and marker polygons match the declared local port coordinates; actual instance transforms yield the declared global port centers and orientations; declared component bounds match the GDS optical geometry; and the eight mapped corridors remain covered.**

It does not establish internal MMI behavior, optical splitting/combining ratios, phase shift, optical performance, DRC/LVS, process compliance, bend/spacing qualification, Tian reproduction, or foundry qualification. No PhotonForge comparison, cloud solver, paid service, or FlexCredits use is included.
