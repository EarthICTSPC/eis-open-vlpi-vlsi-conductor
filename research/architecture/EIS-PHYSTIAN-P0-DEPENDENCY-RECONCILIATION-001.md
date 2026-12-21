# EIS-PHYSTIAN-P0-DEPENDENCY-RECONCILIATION-001

**Status:** IMPLEMENTED IN DRAFT — IMPORT NAMESPACE CORRECTION UNDER CI  
**Date:** 2026-12-21  
**Parent:** EIS-PHYSTIAN-FOUNDATION-001 / PR #158

## 1. Reconciled dependency decision

The initial foundation audit used Physlib master snapshot `9b3ba298d858c3d65053fbd8ce5ed0a5e31e4f72`. That snapshot contains the general frequency/wavelength modules and Fourier foundations, but not the later EIS interference module.

The reviewed interference implementation is currently branch-only in Physlib PR #2:

- PR: https://github.com/EarthICTSPC/physlib/pull/2
- Exact head: `7e4745113db191c688200864dfb8a13695aca89a`
- File: `PhyslibAlpha/Optics/Interference.lean`
- Git blob SHA-1: `4d322a2e1f6c25e10e9796db9712c83986d170dd`
- Recorded CI run #10: https://github.com/EarthICTSPC/physlib/actions/runs/46899572487

For this isolated downstream smoke test, PhysTian pins the Physlib Git dependency directly to that exact commit. This makes the source dependency explicit without representing PR #2 as merged. The dependency must be reviewed and updated through a deliberate pin change if the upstream PR changes.

The dependency package is named `Physlib`; its Lake configuration pins Mathlib to `v4.36.0`. PhysTian uses Lean `leanprover/lean4:v4.36.0`.

## 2. Minimal downstream project

Added under `formal/PhysTian/`:

- `lean-toolchain`: exact Lean 4.36.0 pin.
- `lakefile.toml`: Physlib Git dependency pinned to the PR #2 head commit.
- `PhysTian.lean`: library root.
- `PhysTian/FoundationImports.lean`: import and declaration-resolution smoke test.

The smoke test imports:

- `Physlib.Optics.Frequency`
- `Physlib.Optics.Wavelength`
- `PhyslibAlpha.Optics.Interference`

It checks the two dimensional optical quantity types and all three already-reviewed interference declarations. It defines no duplicate interference identity or theorem.

## 3. CI gate

Workflow: `.github/workflows/eis-phystian-p0-import-smoke-001.yml`

The workflow:

1. Installs the exact Lean 4.36.0 toolchain with Elan.
2. Runs `lake update` in the downstream project and emits the generated Lake manifest.
3. Retrieves the Mathlib cache.
4. Builds the PhysTian library and checks the import module.
5. Uploads the manifest, toolchain, source hashes, and Conductor commit as a CI artifact.

The workflow does not execute a photonic simulator, PDK, layout tool, or physical design operation.

### 3.1 Workflow setup corrections

Two initial attempts failed before dependency resolution or Lean compilation:

- Run #1 used the repository-root toolchain path and could not find a default Lean toolchain.
- Run #2 correctly targeted `formal/PhysTian` and installed Lean 4.36.0, but the Lean action required a pre-existing `lake-manifest.json` before it would configure the package. This project intentionally generates the manifest with `lake update`, so that action ordering was unsuitable.

The workflow was changed to install the pinned toolchain directly with Elan first, then run `lake update` in the PhysTian project.

Run #7 then completed dependency resolution and Mathlib cache retrieval successfully, and built the Physlib interference module, frequency module, and wavelength module. The downstream import file failed because it incorrectly tried to reference the frequency and wavelength type names under `Physlib.Optics`. The source uses `@[expose] public section`, so those declarations are exposed as `Frequency` and `Wavelength` in the importing module's namespace. The smoke test was corrected to check those exposed declarations directly. This is a namespace-resolution correction, not a failure in the upstream Physlib modules or interference theorems.

Corrected source commit: `69d2e2a273c4483895f77e27cd059267cab6e7dc`. CI run #9 is the acceptance candidate and is queued at the time of this document update. P0 remains unaccepted until that run completes the build and import steps successfully.

## 4. Acceptance criteria

P0 passes only if a successful hosted run is tied to the exact PhysTian branch head and records:

- the exact Conductor source commit;
- Lean 4.36.0;
- Physlib revision `7e4745113db191c688200864dfb8a13695aca89a`;
- resolved Mathlib revision;
- successful import and build of all six checked declarations/types.

A successful build establishes dependency resolution and Lean import compatibility for this minimal project. It does not qualify the entire Physlib package, prove a Kramers–Kronig relation, establish detector physics, or validate a physical device.

## 5. Known limitation and follow-up

Physlib PR #2 is still open and unmerged. This project intentionally pins its exact commit rather than waiting for or assuming a merge. Before the dependency is treated as a long-term stable foundation, review the PR #2 final diff and its source/CI evidence; if the PR is revised, update the pin and repeat the smoke test.

The generated `lake-manifest.json` is currently produced in CI and retained as evidence. If this prototype becomes a continuing project, commit the reviewed generated manifest to freeze the full transitive dependency graph, including Mathlib and any other transitive packages.

Do not add Kramers–Kronig or material-response theorems until P0 is accepted and the required mathematical assumptions/API inventory is separately reviewed.

## 6. Scope

No Physlib source changes, merge, upstream contribution, paid compute, simulation, external data acquisition, foundry engagement, PDK execution, layout generation, DRC/LVS, fabrication, or measurement are included or authorized.
