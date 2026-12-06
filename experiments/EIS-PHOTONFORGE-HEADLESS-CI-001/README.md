# EIS-PHOTONFORGE-HEADLESS-CI-001

**Status:** experimental, first measurement baseline pending CI execution.

## Purpose

Establish a no-GUI, reproducible GitHub Actions baseline for the headless photonic physical-design toolchain and measure hierarchical layout construction plus OASIS serialization at increasing replicated-unit counts.

This experiment is deliberately separate from existing EIS contracts and branches.

## Scope of this first increment

- Install and import PhotonForge Community in a headless Python runner.
- Install and use the KLayout Python database API.
- Construct a synthetic hierarchical layout containing 1, 10, 100, and 1,000 repeated RU-like cells.
- Export and reload OASIS for each size.
- Record generation/export/reload time, file size, cell/instance/shape counts, and process peak RSS.
- Preserve machine-readable CSV and JSON results as GitHub Actions artifacts.

The geometry is a synthetic software-integration fixture. It is **not** Tian geometry, an EIS target-PDK design, or a foundry-qualified layout.

## Explicit non-goals

- No GUI, LiveViewer, browser, or GUI automation.
- No paid Tidy3D/FlexCompute simulations or FlexCredit consumption.
- No foundry PDK or proprietary rule deck.
- No claim of DRC/LVS verification in this first increment.
- No claim that this small sweep establishes VLPI-scale capacity.
- No architecture generation or CRC reduction is delegated to PhotonForge/KLayout.

## Interpretation

This first CI run measures the physical-layout backend's basic headless environment and a controlled hierarchical-layout serialization workload. It does not measure EIS design-space reduction. The EIS requirements/RU contracts/CRC remain upstream authorities; geometry generation and physical checks remain downstream.

The KLayout database benchmark is intentionally independent of PhotonForge's undocumented or version-sensitive layout-construction API. PhotonForge is imported and version-recorded, while KLayout performs the explicitly described synthetic layout workload. A later increment can add a PhotonForge-native PCell/layout fixture after its exact 2.2 API is pinned and verified.

## Acceptance

A run is useful if it:
1. records the installed PhotonForge and KLayout versions;
2. creates and reloads every OASIS fixture without GUI dependencies;
3. produces one CSV row per requested size;
4. preserves the JSON manifest and OASIS outputs as GitHub Actions artifacts.

A failed import, export, or reload is a failed integration result, not a reason to infer capacity. Peak RSS is process-wide high-water RSS as reported by the runner and should be interpreted as an approximate runner measurement.

## Next gates

- Add a known-good/known-bad KLayout DRC fixture and capture result databases.
- Add matching/mismatching schematic-vs-layout LVS fixtures.
- Verify the PhotonForge headless build API against a pinned release.
- Add protected-runner verification with an authorized EIS SOI PDK and its authorized rule decks. Never place controlled PDK material or credentials in this public repository.
- Only after these checks, expand the hierarchy/geometry sweep and report scaling limits.

## Reproduction

Run the workflow **EIS PhotonForge Headless CI** from GitHub Actions, or run:

```bash
python -m pip install "photonforge>=2.2,<2.3" "klayout>=0.29.12"
python experiments/EIS-PHOTONFORGE-HEADLESS-CI-001/run_layout_sweep.py \
  --output-dir artifacts --sizes 1 10 100 1000
```

No simulation is submitted.
