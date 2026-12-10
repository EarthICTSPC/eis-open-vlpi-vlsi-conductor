# EIS-LOGICAL-TO-PHYSICAL-001

**Status:** First headless gdsfactory candidate implementation; CI evidence pending.  
**Architecture contract:** [EIS-PHYSICAL-LAYOUT-OPTIMIZER-001](../../docs/architecture/EIS-PHYSICAL-LAYOUT-OPTIMIZER-001.md)

## Objective

Demonstrate a small, headless logical-to-physical path for one generic MZI:

Lean 4 logical netlist → backend-neutral constraints → gdsfactory candidate → GDS export/reopen → independent KLayout inspection → evidence report.

This is an EIS-generated candidate. It is not a reproduction of the Tian et al. chip.

## Current milestone

- Lean 4.36.0 minimal typed logical topology: GitHub Actions green, run #4.
- Constraint lowering: implemented as deterministic Python/YAML → JSON transformation; preserves evidence labels and identifies constraints not enforced by the initial backend.
- First gdsfactory candidate: implemented; GitHub Actions execution pending.
- GDS export/reopen: implemented in the candidate workflow; pending CI result.
- KLayout independent inspection: deliberately deferred until the gdsfactory candidate exists and passes its own checks.
- PhotonForge comparison: deliberately deferred until after the gdsfactory baseline and KLayout inspection.

## Scope

- One 1×2 splitter, two arms, one phase shifter, one 2×2 combiner.
- Explicit typed optical ports and connections.
- Lean 4 logical well-formedness checks.
- Deterministic backend-neutral constraint lowering.
- gdsfactory as the first executable backend.
- KLayout as a later independent inspection tool.
- PhotonForge API comparison is bounded and informational; it does not gate the gdsfactory baseline.
- Nazca evaluation is deferred until after the baseline.

## Files

- logical_netlist.yaml: declared topology and typed connections.
- constraints.yaml: initial technology/constraint profile; all provisional numeric values are explicitly marked ASSUMED.
- lower_constraints.py: validates the source schema and lowers values without inventing missing technology rules.
- build_gdsfactory_candidate.py: builds one generic MZI using gdsfactory's generic PDK, exports GDS, reopens it, and records a manifest.
- test_constraint_lowering.py: checks determinism, provenance retention, and rejection of missing hard constraints.
- test_candidate_manifest.py: checks GDS hash, round-trip evidence, and explicit unknown/deferred checks.

## Evidence boundary

The 0.45 µm width, 5 µm bend-radius placeholder, 5 µm spacing placeholder, and MZI scaffold dimensions are ASSUMED. They are not foundry design rules and are not claimed as Tian physical dimensions.

The first backend applies the assumed waveguide width as a cross-section construction input. It does not independently establish minimum bend radius, minimum spacing, physical connectivity equivalence, optical performance, or foundry DRC/LVS. Those fields remain explicitly unchecked or unknown.

The GDS round-trip through gdsfactory is a format/export sanity check, not an independent layout verification. KLayout inspection is the next separate gate.

## Run locally

Install gdsfactory==9.45.0 and PyYAML>=6,<7, then run:
- python test_constraint_lowering.py
- python lower_constraints.py --input constraints.yaml --output build/physical_constraints.json
- python build_gdsfactory_candidate.py --constraints build/physical_constraints.json --source-constraints constraints.yaml --output-dir build
- python test_candidate_manifest.py

## CI jobs

The workflow runs the Lean 4 logical build and the Python/gdsfactory candidate pipeline as separate jobs. The GDS and JSON evidence files are uploaded as a workflow artifact after the candidate checks pass.

## Resource policy

Local/offline only. No Tidy3D cloud execution, FDTD, paid API, FlexCredits, foundry PDK, GUI dependency, or fabrication qualification is authorized by this experiment.
