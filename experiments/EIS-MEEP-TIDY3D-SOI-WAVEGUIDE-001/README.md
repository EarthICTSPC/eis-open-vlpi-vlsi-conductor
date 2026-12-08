# EIS-MEEP-TIDY3D-SOI-WAVEGUIDE-001

## Frozen first comparison

This experiment defines one idealized straight SOI waveguide as a controlled cross-solver comparison. It is deliberately not a GlobalFoundries PDK model.

- Silicon core: 500 nm wide x 220 nm high.
- Buried oxide: 2.0 um.
- Top cladding: air.
- Wavelength: 1.55 um.
- Target mode: fundamental TE-like.
- Solver class: 3D FDTD in Meep and Tidy3D.
- Material inputs: constant real indices (Si 3.476, SiO2 1.444, air 1.0).

The refractive indices are explicitly **ASSUMED_CONTROLLED_BENCHMARK_INPUT**. They are not a measured material dataset, foundry process specification, or GlobalFoundries PDK. The purpose is to compare numerical implementations under identical inputs before introducing foundry-specific data.

## Acceptance discipline

Each solver must independently demonstrate mesh/time convergence. Only then may we compare effective index, transmission, reflection, and field profiles. The thresholds in benchmark.json are provisional engineering comparison targets, not qualification limits.

A result must retain solver/version, exact geometry, material assumptions, mesh, boundaries, source/monitor placement, raw data hashes, postprocessing revision, convergence evidence, and resource accounting.

## Resource boundary

Meep local/CI execution is permitted. Tidy3D cloud submission is blocked until Art explicitly authorizes a FlexCredits budget. This contract commit and its validation workflow make no cloud calls and spend zero FlexCredits.

## Foundry boundary

This is not a GlobalFoundries PDK experiment. The foundry NDA and any PDK license/access approval remain separate. Do not copy foundry-confidential PDK material or credentials into this repository or a third-party service without checking the applicable agreements and permissions.

## Next executable milestone

Implement and run the Meep 3D FDTD case locally in GitHub Actions, preserving raw monitor data and convergence evidence. Then prepare the Tidy3D case with the same frozen inputs; submit only after the separate resource gate is explicitly approved.
