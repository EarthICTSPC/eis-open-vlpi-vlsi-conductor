# EIS-TIAN-END-TO-END-COMPILE-001

Status: **G0 scaffold submitted to CI; no proof result claimed yet.**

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

## Gates

- **G0 — reproducible project/toolchain:** Lake resolves the pinned Lean/Mathlib project and compiles `EISKKA.CompileGate`. This initial commit tests only G0.
- **G1 — RefinementCore:** add the supplied netlist semantics and component proofs; repair compiler errors without `sorry`.
- **G2 — VLPIContract:** add the supplied contract source and compile it unchanged first; any signature change gets a separately reviewed contract revision.
- **G3 — TianInterferenceKernel:** add the kernel source and prove the optical identity against the actual G1/G2 interfaces.
- **G4 — end-to-end witness:** add the witness only after G1–G3 compile. Correct the correlated 16-frame error budget explicitly; do not use the invalid distance-decay envelope.
- **G5 — Python attestation:** only after Lean proof compilation; remove environment-specific absolute paths and secrets from source; test runner/attestation separately.

## Evidence rules

A green G0 run proves only that the isolated toolchain and probe compile. It does **not** prove the Tian witness, the KKA physical implementation, ENOB=8, energy reduction, CO2e reduction, or hardware performance.

No `sorry`, no unmarked axioms, no invented measurements, and no qualification from solver success alone. Statistical RFF assumptions, if retained, must be explicitly labeled as assumptions and cannot be presented as deterministic per-entry decay.
