# EIS-TIAN-END-TO-END-COMPILE-001

Status: **G0 PASS; G1 BLOCKED by one remaining coupler proof elaboration error.**

## Purpose

Create a reproducible, isolated Lean project for the Tian end-to-end witness.
This is also a first test of the EIS **tools Conductor**: the compiler,
package resolver, dependency cache, and CI runner are governed as tools,
separately from the VLPI chip/design Conductor.

## Isolation

- Branch: `exp/eis-tian-end-to-end-compile-001`
- No edits to Physlib, the MCP concurrency experiments, or the main branch.
- No paid FlexCompute/Tidy3D jobs.
- No GUI or manual layout workflow.

## Toolchain decision

This experiment uses the EIS repository's established Lean/Mathlib pin:
`leanprover/lean4:v4.36.0` and Mathlib tag `v4.36.0`.

The uploaded proposal mentions Lean v4.15.0 as a paper pin. That is a distinct reproduction target and is not silently substituted here. If exact paper-era reproduction is required, it should be a separate matrix leg after this baseline is green.

## Gates and current evidence

- **G0 — reproducible project/toolchain: PASS.** Run #12 successfully installed Lean v4.36.0, resolved Lake dependencies, fetched the Mathlib cache, and compiled `EISKKA.CompileGate`.
- **G1 — RefinementCore: BLOCKED.** The same run fails only at `EISKKA/Photonics/RefinementCore.lean:146`: the second `simp only` in `coupler50_refines_unitary` reports `simp made no progress`. The prior `WithLp.toLp` port/scattering repairs and the compositional proof changes elaborated far enough that no other error is reported in this run.
- **G2 — VLPIContract:** not started. Add and compile the supplied contract source unchanged first; any signature change gets a separately reviewed contract revision.
- **G3 — TianInterferenceKernel:** not started. Add the kernel source and prove the optical identity against the actual G1/G2 interfaces.
- **G4 — end-to-end witness:** not started. Add the witness only after G1–G3 compile. Correct the correlated 16-frame error budget explicitly; do not use the invalid distance-decay envelope.
- **G5 — Python attestation:** not started. Only after Lean proof compilation; remove environment-specific absolute paths and secrets from source; test runner/attestation separately.

## Latest CI evidence

- Workflow run: [#12](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49130340590)
- Result: failed at G1; G0 compile probe succeeded.
- Job: `151131700490`
- Compiler: Lean v4.36.0; Mathlib v4.36.0.
- Exact diagnostic and interpretation are recorded in `G1-CI-STATUS.md`.

## Evidence rules

A green G0 run proves only that the isolated toolchain and probe compile. It does **not** prove the Tian witness, the KKA physical implementation, ENOB=8, energy reduction, CO2e reduction, or hardware performance.

No `sorry`, no unmarked axioms, no invented measurements, and no qualification from solver success alone. Statistical RFF assumptions, if retained, must be explicitly labeled as assumptions and cannot be presented as deterministic per-entry decay.
