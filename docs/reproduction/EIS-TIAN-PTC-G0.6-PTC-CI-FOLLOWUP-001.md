# G0.6 follow-up — PTC correction CI result and second correction

**Date:** 2026-12-29

## First correction result

Workflow run [52461569068](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/52461569068) completed with **FAILURE** on commit `0e49f24f6098f85e5456bf2eda423a3f148e483f`.

The retrieved job log showed the first automated edit had produced:
- duplicate token sequence `noncomputable noncomputable def` at the amplitude declaration;
- an invalid `noncomputable` placement before `mziFieldPhase`;
- unresolved `EISKKA.Field` and `Field.polar` references following the parse/elaboration errors;
- further unsolved goals in the PTC file.

This is an edit defect introduced by the first correction. The prior status must not be represented as a successful repair.

## Second correction

The source at the failed commit was inspected directly. The follow-up correction:
- restores exactly one `noncomputable` modifier on `mziFieldAmplitude`;
- restores `mziFieldPhase` to its prior `def` form;
- explicitly qualifies the constructor as `EISKKA.Field.polar`.

Commit: `53919e14a2667869d452542dcac71ad409e5daa7`.

The PTC branch's current check is queued:
- check-run: 162503146838
- workflow run: [52524831094](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/52524831094)
- head SHA: `53919e14a2667869d452542dcac71ad409e5daa7`

No PASS is claimed. Await completion and inspect the complete Lean build log. The log from the failed run also emitted warnings that declarations used `sorry` after elaboration failures; those must be re-evaluated on a clean build and any actual `sorry` in source must remain a hard failure.

## Sequencing and scope

Do not start the KKA bridge repair until the corrected PTC branch has a clean CI result. Once PTC is green, repair `PhysLeanBridge.lean` in isolation on PR #186, then address the other KKA project-wide errors as separate work. Keep PR #187's tensor-contract failure independent until its own exact job diagnostics are retrieved.

No PR has been merged, approved, or closed. No physical correctness or Tian equivalence is claimed.
