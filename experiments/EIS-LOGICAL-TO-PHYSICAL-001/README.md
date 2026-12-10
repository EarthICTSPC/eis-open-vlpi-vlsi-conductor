# EIS-LOGICAL-TO-PHYSICAL-001

**Status:** Headless gdsfactory candidate implemented; independent KLayout inspection added; CI evidence pending.  
**Architecture contract:** [EIS-PHYSICAL-LAYOUT-OPTIMIZER-001](../../docs/architecture/EIS-PHYSICAL-LAYOUT-OPTIMIZER-001.md)

## Objective

Demonstrate a small, headless logical-to-physical path for one generic MZI:

Lean 4 logical netlist → backend-neutral constraints → gdsfactory candidate → GDS export/reopen → independent KLayout database inspection → evidence report.

This is an EIS-generated candidate. It is not a reproduction of the Tian et al. chip.

## Current milestone

- Lean 4.36.0 minimal typed logical topology: GitHub Actions green, run #4.
- Constraint lowering: implemented as deterministic Python/YAML → JSON transformation; preserves evidence labels and identifies constraints not enforced by the initial backend.
- First gdsfactory candidate: implemented; GitHub Actions execution pending.
- GDS export/reopen: implemented; prior CI run passed.
- KLayout independent inspection: batch-mode parser and report validator added to CI; KLayout cell inventory uses the supported `each_cell()` iterator; result pending.
- PhotonForge comparison: deliberately deferred until the KLayout baseline is green.

## Scope

- One 1×2 splitter, two arms, one phase shifter, one 2×2 combiner.
- Explicit typed optical ports and connections.
- Lean 4 logical well-formedness checks.
- Deterministic backend-neutral constraint lowering.
- gdsfactory as the first executable backend.
- KLayout as an independent GDS database parser and structural inspector.
- PhotonForge API comparison is bounded and informational; it does not gate the gdsfactory baseline.
- Nazca evaluation is deferred until after the baseline.

## Files

- logical_netlist.yaml: declared topology and typed connections.
- constraints.yaml: initial technology/constraint profile; all provisional numeric values are explicitly marked ASSUMED.
- lower_constraints.py: validates the source schema and lowers values without inventing missing technology rules.
- build_gdsfactory_candidate.py: builds one generic MZI using gdsfactory's generic PDK, exports GDS, reopens it, and records a manifest.
- test_constraint_lowering.py: checks determinism, provenance retention, and rejection of missing hard constraints.
- test_candidate_manifest.py: checks GDS hash, round-trip evidence, and explicit unknown/deferred checks.
- inspect_gds_klayout.py: opens the exported GDS with KLayout's batch database API and records cell, layer, shape, and bounding-box inventory.
- test_klayout_inspection.py: checks the KLayout report against the exact GDS hash and preserves the limits of the inspection.

## Evidence boundary

The 0.45 µm width, 5 µm bend-radius placeholder, 5 µm spacing placeholder, and MZI scaffold dimensions are ASSUMED. They are not foundry design rules and are not claimed as Tian physical dimensions.

The first backend applies the assumed waveguide width as a cross-section construction input. It does not independently establish minimum bend radius, minimum spacing, physical connectivity equivalence, optical performance, or foundry DRC/LVS. Those fields remain explicitly unchecked or unknown.

The GDS round-trip through gdsfactory is a format/export sanity check, not an independent layout verification. KLayout provides an independent GDS database parse and structural inventory. It does not yet establish optical port connectivity, bend-radius compliance, spacing compliance, DRC/LVS, optical performance, or foundry qualification.

## Run locally

Install gdsfactory==9.45.0 and PyYAML>=6,<7, then run:
- python test_constraint_lowering.py
- python lower_constraints.py --input constraints.yaml --output build/physical_constraints.json
- python build_gdsfactory_candidate.py --constraints build/physical_constraints.json --source-constraints constraints.yaml --output-dir build
- python test_candidate_manifest.py

## CI jobs

The workflow runs the Lean 4 logical build and the Python/gdsfactory/KLayout candidate pipeline as separate jobs. KLayout is installed as a headless system package and opens the GDS independently of gdsfactory. The GDS and JSON evidence files, including the KLayout inspection report, are uploaded as a workflow artifact after the checks pass.

## Resource policy

Local/offline only. No Tidy3D cloud execution, FDTD, paid API, FlexCredits, foundry PDK, GUI dependency, or fabrication qualification is authorized by this experiment.
