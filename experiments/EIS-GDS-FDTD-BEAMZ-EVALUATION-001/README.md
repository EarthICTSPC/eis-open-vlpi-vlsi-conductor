# EIS-GDS-FDTD-BEAMZ-EVALUATION-001

## Purpose

Evaluate SiEPIC's existing `gds_fdtd` framework and its BeamZ adapter as a separate, open, local execution path for EIS Conductor. This branch is independent of, and does not modify, the frozen `EIS-MEEP-TIDY3D-SOI-WAVEGUIDE-001` Meep/Tidy3D comparison contract.

## Question

Can a machine-readable idealized SOI waveguide specification drive geometry construction, a local open FDTD run, canonical S-matrix export, and mesh-refinement evidence in headless CI without a GUI, FlexCredits, a commercial license, or foundry PDK?

## Evaluation design

- Input: `technology.yaml` and `evaluation.json`.
- Geometry: straight 3.0 µm silicon waveguide, 0.50 µm wide × 0.22 µm high.
- Stack: 2.0 µm SiO2 substrate, 1.0 µm air superstrate.
- Wavelength: 1.55 µm; fundamental TE-like, single-mode BeamZ scope.
- Material indices: Si 3.476, SiO2 1.444, air 1.0; controlled assumptions, not a GF PDK.
- Frontend: gdsfactory-generated geometry converted by gds_fdtd.
- Engine: BeamZ CPU; no GPU requirement, no cloud engine.
- Mesh sweep: gds_fdtd mesh settings 6, 8, 10. These are framework mesh settings, not the cells-per-wavelength values in the frozen Meep/Tidy3D contract.

## Execution gates

The runner explicitly calls `validate()`, `build()`, `estimate()`, and then `run()`. The first three are offline previews. Only `run()` executes the local BeamZ simulation. There are no cloud credentials, network calls, or paid solver calls in this workflow.

## Evidence

The run writes:
- one canonical `.npz` S-matrix per mesh;
- `summary.json` with package versions, geometry/material inputs, ports, mesh settings, S11/S21, successive through-path change, and evidence labels;
- SHA-256 hashes for the machine-readable inputs and S-matrix outputs.

The convergence values are reported, not silently promoted to foundry qualification. The first run is an evaluation baseline; tolerances must be reviewed against the observed numerical behavior before a pass/fail qualification gate is set.

## Non-goals

- No change to the frozen Meep/Tidy3D contract.
- No Tidy3D cloud run or FlexCredit spend.
- No GlobalFoundries PDK, NDA material, foundry DRC/LVS, fabrication, or qualification claim.
- No GUI, notebook, or interactive desktop dependency.
- No claim that the BeamZ and Meep solvers are numerically equivalent.

## Reproducibility

The workflow pins gds_fdtd 0.7.2 and BeamZ 0.5.3, records runtime versions, runs headlessly on GitHub Actions CPU, and uploads the generated evidence as a workflow artifact. Upstream framework source and API are pinned by the recorded release version; the EIS runner itself remains in this repository.
