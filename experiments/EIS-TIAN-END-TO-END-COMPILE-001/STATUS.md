# EIS-TIAN-END-TO-END-COMPILE-001 — Status

Updated: 2026-12-13

## Current gate

**G1: NOT PASSED.** The isolated Lean project setup is operational, but
`EISKKA.Photonics.RefinementCore` does not yet compile.

## Latest observed run

- GitHub Actions run: [#12](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49130340590)
- Run ID: `49130340590`
- Tested source commit before this status correction: `018a6064826126cbf058bb5ddfa398351d023432`
- Toolchain: Lean `v4.36.0`; Mathlib dependency `v4.36.0`
- Elan installation: PASS
- Lake dependency resolution: PASS
- Mathlib cache: PASS
- `EISKKA.CompileGate`: compiled
- `EISKKA.Photonics.RefinementCore`: FAILED

## Current compiler blocker

The only reported hard error in the latest compiler output is:

```
EISKKA/Photonics/RefinementCore.lean:146:4: error: simp made no progress
```

This is in the 50/50 coupler squared-norm proof, in the attempted expansion
of complex norm-squared expressions. The proof is not accepted and must not
be described as compiled.

## Scope and interpretation

- The G0 toolchain/API probe is successful.
- G1 is blocked on the concrete `RefinementCore` proof.
- No Tian end-to-end witness has been compiled.
- No physical-device qualification, simulation result, measured ENOB,
  video-admissibility result, energy advantage, or CO2e reduction is established
  by this experiment.
- No `sorry` or axiom has been introduced as a workaround.
- The stale Lean 4.15.0 comment in `RefinementCore.lean` has been corrected
  to match the actual Lean/Mathlib 4.36.0 experiment pin.

## Next action

Repair the coupler norm identity with a minimal Lean 4.36.0 proof, then rerun
the complete `lake build EISKKA` gate. Do not advance to G2 until G1 is green.


## Follow-up: run #18 and coefficient normalization

- Run [#18](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49145779230)
  tested commit `2f13e597e5197ef815fdb7d887f77eb73deafef2` and FAILED.
- The explicit conversion to `Complex.normSq` succeeded in exposing the
  remaining real-coordinate identity. The compiler diagnostic reduced the
  goal to equality of the four input/output real and imaginary square terms,
  with coefficient `2 * (Real.sqrt 2)⁻¹ ^ 2`.
- Follow-up commit `d7bf884c81558765bfe443fce5ea2c6b6e411b66`
  adds the explicit coefficient lemma
  `(Real.sqrt 2)⁻¹ ^ 2 * 2 = 1`, proved from
  `Real.sq_sqrt`, before closing the polynomial identity.
- The new source revision has been pushed. A fresh CI result has not yet been
  confirmed. G1 remains **NOT PASSED**; G2 remains blocked.
