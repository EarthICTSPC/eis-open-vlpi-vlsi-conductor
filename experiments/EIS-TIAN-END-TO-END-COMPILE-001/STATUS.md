# EIS-TIAN-END-TO-END-COMPILE-001 — Status

Updated: 2026-12-14

## Current gate

**G1: PASSED.** GitHub Actions run #30 completed `lake build EISKKA`
successfully under Lean/Mathlib 4.36.0. The supplied unchanged
`EISKKA.Contracts.VLPIContract` is now staged as the separate G2 compile gate;
its result is pending.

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


## Follow-up: run #21 and ring normalization

- Run [#21](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49153908557)
  tested commit `811ba028b9b8ffddb5ed53f185ea5e5a4a7e0f4c` and FAILED.
- The coupler proof reached the final real-coordinate polynomial identity.
  The remaining coefficient was displayed as
  `(Real.sqrt 2)⁻¹ ^ 2 * 2`; the `ring` tactic did not normalize the
  inverse-square coefficient. This is a narrower blocker than the previous
  rewrite failure, not a successful proof.
- Follow-up commit `e3b638d26b0af911bcc53a6d2bb1d60c1dca1590`
  replaces `ring` with Lean's suggested `ring_nf` normalization.
- Run [#22](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49154199432)
  is running against that commit. Its compile result is pending.
- G1 remains **NOT PASSED** until the complete `lake build EISKKA` succeeds.
  G2 remains blocked; no end-to-end or physical qualification claim is made.


## Follow-up: run #22 and association-aware coefficient rewrite

- Run [#22](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49154199432) completed **FAILED** against `e3b638d26b0af911bcc53a6d2bb1d60c1dca1590`.
- Lean 4.36.0, Lake dependency resolution, Mathlib cache, and the small `EISKKA.CompileGate` target succeeded. The full build failed only at the coupler norm identity in `RefinementCore.lean`.
- `ring_nf` did not normalize the shared coefficient because the expression was associated as `x² * ((sqrt 2)⁻¹ ^ 2) * 2`. The diagnostic confirms the remaining goal is exactly the real-coordinate power identity.
- Commit `5257b0a1d9a7af85db21de698ee2342b15df64c2` now explicitly proves `(Real.sqrt 2)⁻¹ ^ 2 * 2 = 1`, reassociates multiplication with `simp_rw [mul_assoc, hcoef]`, then closes the polynomial identity with `ring`. This is a proof repair, not a weakened theorem.
- A fresh CI run for this source commit must pass the complete `lake build EISKKA` before G1 can be marked green.
- **Current status: G1 NOT PASSED; G2 BLOCKED.** No Tian end-to-end certificate or physical/energy/CO2e qualification is established.


## Follow-up: run #24 and multiplication association

- Run [#24](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49156367005) completed **FAILED** against source commit `5257b0a1d9a7af85db21de698ee2342b15df64c2`.
- Toolchain installation, Lake dependency resolution, and Mathlib cache all passed. The full `lake build EISKKA` stopped at `RefinementCore.lean:155:13`, where `simp` made no progress.
- The failure is in the rewrite application, not the mathematical coefficient lemma: the expression is left-associated as `(x * ((sqrt 2)⁻¹)^2) * 2`, while the lemma is stated for `((sqrt 2)⁻¹)^2 * 2`.
- Commit `06408e838036aabcca7f6f8c7c60e2c179069101` changes the rewrite direction to `simp_rw [← mul_assoc, hcoef]`, so the coefficient is grouped before rewriting. This is a targeted tactic repair; theorem statement unchanged.
- A new CI run is required. **G1 NOT PASSED; G2 BLOCKED.**


## Follow-up: run #26 and coefficient rewrite diagnostic

- Run [#26](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49164392951)
  completed **FAILED** against source commit
  `06408e838036aabcca7f6f8c7c60e2c179069101`.
- Lean `v4.36.0` installation, Lake dependency resolution, Mathlib cache,
  and `EISKKA.CompileGate` succeeded. The complete build still fails in
  `EISKKA.Photonics.RefinementCore`.
- The sole hard compiler error is at
  `RefinementCore.lean:155:13`: `simp made no progress` in the
  coefficient-normalization step of the 50/50 coupler squared-norm proof.
  This confirms that the current rewrite tactic does not match the
  elaborated expression; it does not invalidate the underlying power
  conservation identity.
- The next repair must inspect the exact elaborated goal at this point and
  normalize the denominator/coefficient with a matching typed lemma. Do not
  replace the theorem with a weaker statement or introduce `sorry`/axioms.
- **G1 remains NOT PASSED; G2 remains BLOCKED.** No Tian end-to-end witness,
  simulation, physical qualification, measured ENOB, video-admissibility,
  energy-advantage, or CO2e-reduction claim is established.
- The documentation learning path was merged separately in PR #114; this
  formal experiment remains on its isolated branch.


## G1 acceptance: run #30

- Run [#30](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49231923069)
  completed **SUCCESS** against commit
  `9ad5fc2023349ae1296b0618ef3e964f906e77db`.
- Pinned Lean `v4.36.0`, Lake dependency resolution, and Mathlib cache all
  passed. The log confirms `lake build EISKKA` completed successfully
  (18,254 jobs), including `EISKKA.Photonics.RefinementCore`.
- The coupler 50/50 squared-norm proof now compiles using the direct
  denominator identity `sqrt 2 * sqrt 2 = 2`; no theorem was weakened and
  no `sorry` or axiom was introduced.
- This is a formal compilation result for the isolated EISKKA refinement
  project only. It is not a Tian device reproduction, simulation, physical
  qualification, measured ENOB, video-admissibility, energy advantage, or
  CO2e reduction.

## G2 staging: supplied VLPI contract

- The supplied `EISKKA/Contracts/VLPIContract.lean` has been added byte-for-byte
  from the canonical uploaded source as
  `experiments/EIS-TIAN-END-TO-END-COMPILE-001/EISKKA/Contracts/VLPIContract.lean`.
- The workflow now runs G1 first, then separately invokes
  `lake build EISKKA.Contracts.VLPIContract` as G2. No edits to the contract
  theorem statements or declarations were made.
- G2 is **PENDING** until that separate target compiles under the pinned
  toolchain. In particular, this gate tests the supplied source as written;
  any compiler failure will be recorded rather than patched in-place.


## G2 baseline result: run #34

- Run [#34](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49299311470) tested commit `406a499950de41d6891718ecd8d781716bcd1316`.
- Lean 4.36.0 installation: PASS; Lake dependency resolution: PASS; Mathlib cache: PASS.
- G1 `lake build EISKKA`: PASS again (18,254 Lake jobs; the log reports the refinement core and compile probe built successfully).
- G2 invoked the supplied contract unchanged with `lake env lean EISKKA/Contracts/VLPIContract.lean`: FAIL. This is now a genuine Lean source/typechecking failure, not a missing Lake target.
- Diagnostics include noncomputable definitions depending on `Complex.instNorm` and `Real.sqrt`; unresolved `Nat.dist` / related distance lemmas; downstream proof failures in the distance-fiber/cardinality argument and matrix-sum rearrangement; and a matrix subtraction elaboration issue.
- The source remains unchanged. No `sorry`, axiom, theorem weakening, or in-place source repair was introduced.

## Interpretation and next action

The project/toolchain path is working reproducibly in a fresh GitHub-hosted runner. G1 is a real successful Lean build, not merely configuration. G2 is also a real Lean invocation, and it has exposed multiple source-level blockers in the supplied contract. The next step is a separate repair branch with small, independently compiled changes: first establish the module's noncomputable boundary and an explicit natural-number distance definition, then repair the dependent proofs one diagnostic at a time. Preserve this unchanged G2 baseline for comparison. Do not treat a successful compile as validation of the contract's physical assumptions, provenance, temporal workload model, or dimensionally correct CO2e calculation.


## G2 repair branch: run #39

- Run [#39](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49306852406)
  completed **FAILED** against repair-branch source commit
  `b47473d96e83dc2e85d56b3ee4651fd529ba681c`.
- Lean 4.36.0 installation, Lake dependency resolution, Mathlib cache, and
  G1 `lake build EISKKA`: **PASS**.
- G2 `lake env lean EISKKA/Contracts/VLPIContract.lean`: **FAIL**.
- The source-level diagnostics are now classified in
  [G2-RUN-39-REPAIR-PLAN.md](G2-RUN-39-REPAIR-PLAN.md): (1) the distance-fiber
  injection attempts to construct a bounded `Fin (N-r)` value using
  membership evidence unavailable to its total map; (2) off-block matrix
  subtraction needs an explicit typing/elaboration repair; and (3) the
  Frobenius proof needs an explicitly instantiated finite-sum interchange.
- No theorem statement was weakened, no `sorry` or axiom was added, and no
  source proof repair is claimed by this documentation commit.
- The original G2 baseline branch remains unchanged. G2R remains **NOT
  PASSED** until a subsequent source revision compiles the full contract.

**Next action:** repair and compile the distance-fiber lemma in isolation
first; then address matrix subtraction, finite-sum interchange, and the full
G2 file in separate, evidence-backed steps. Semantic review of the block
partition, ENOB derivation, CO2e units, and long-form assumptions remains a
separate G3 obligation.

## G2 repair branch: run #43 and separation of architecture work

- Run [#43](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49313703110)
  tested source commit `ecce7b50db8703ec51216a80b56d72eb0ba17e94` and
  completed **FAILED**.
- Lean 4.36.0 installation, Lake dependency resolution, Mathlib cache, and
  G1 `lake build EISKKA`: **PASS** (18,254 jobs).
- G2 `lake env lean EISKKA/Contracts/VLPIContract.lean`: **FAIL**.
- G2R.1 distance-fiber repair is **not accepted**. At line 152, `omega`
  cannot prove the coordinate bound needed to show modulo is the identity.
  The next proof repair must expose the exact finite-index bounds and distance
  equation in a form the arithmetic solver can use; do not assume this lemma
  passed merely because the injection map now elaborates.
- Independent remaining G2 blockers:
  - line 241: subtraction is not elaborating for `Coupling N` minus the
    matrix-valued off-block function; make the intended function/matrix
    subtraction explicit or define the residual entrywise, preserving the
    theorem statement;
  - line 337: finite-sum reordering still leaves an equality between
    `(∑ y, ∑ x, ...)` and `(∑ k, ∑ j, ...)`; prove the index swap explicitly.
- Job log: [run #43 G2 diagnostics](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49313703110/job/151737833150).
- The repair PR description records the exact outcome and keeps G2 proof
  work isolated: [PR #115](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/115).

### Architecture work is separate

- Opened [Issue #116 — Architecture decision: video spatiotemporal photonic
  operator](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/116).
- The issue owns video workload coordinates, required interactions,
  candidate photonic operator families, physical cost/error assumptions,
  provenance, and architecture comparison criteria.
- PR #115 owns only the Lean proof repair. No architecture choice is inferred
  from proof compilation, and no architecture change is to be mixed into
  that PR.
- `BlockPartition` remains a conditional abstract grouping model. It does
  not prove contiguous ranges, maximum occupancy, video locality, or optical
  routing. A physical block/locality assumption requires independent workload
  and photonic mapping evidence.
- No paid simulation is authorized by this issue; source recovery and
  evidence/accounting gates remain prerequisites.

**Current status:** G1 PASS; G2 FAIL; G2R.1 NOT ACCEPTED; matrix subtraction
and finite-sum interchange remain open. No Tian end-to-end witness, video
architecture validation, simulation, physical qualification, energy advantage,
or CO2e reduction is established.


## G2 repair branch: run #44 and next proof diagnosis

- Run [#44](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49317758360) completed **FAILED** against commit `67b6a5156926c240a22d50f4628ecee0c56d815c`.
- The pinned Lean/Mathlib project build completed successfully (18,254 build jobs). The direct command `lake env lean EISKKA/Contracts/VLPIContract.lean` then failed. This confirms that the environment/dependency build is operational while the contract source still does not compile.
- The distance-fiber coordinate-bound attempt did **not** resolve the blocker. The log still reports `omega` failure at line 152 and downstream unsolved injection/cardinality goals. The supplied syntax `omega [hN_sub_add, hdiff1]` also triggers a parser error at line 168; Lean tactic syntax must be repaired before the intended arithmetic proof can be evaluated.
- The matrix residual still fails to elaborate at line 242: Lean cannot synthesize subtraction between `Coupling N` and the inferred raw function type. The next repair should explicitly type the matrix-valued right-hand side or define the residual entrywise, then compile that lemma independently.
- The Frobenius proof still has a finite-sum order mismatch at line 338. The remaining goal is equality of the nested sums over `Fin d` and `Fin N`; establish the index swap explicitly rather than assuming `rw [Finset.sum_comm]` has discharged it.
- No theorem statement was weakened and no `sorry` or new axiom was introduced.
- **Current status:** pinned project build PASS; VLPI contract direct compile FAIL; G2 is not green. This run establishes no physical, video-task, energy, or CO₂e qualification.


## G2 repair branch: run #45

- Run [#45](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49320764989) completed **FAILED** against commit `28d65ac181592713a98dd08541958d7fe9e36c21`.
- The pinned Lean/Mathlib project build passed (18,254 jobs). Direct compilation of `VLPIContract.lean` failed.
- The distance-fiber arithmetic is still not established: Lean reports an `omega` failure at line 152. The four local coordinate-bound subgoals are no longer the main diagnostics, but the cardinality proof still does not close.
- Matrix subtraction remains a typeclass/elaboration failure (now reported at line 254): `HSub (Coupling N) (Fin N → Fin N → ℂ)` cannot be synthesized. The right-hand side needs an explicitly typed matrix value or an entrywise residual definition.
- Finite-sum interchange remains unresolved (line 350): after the attempted `sum_comm`, the two sides differ in the order of summation over `Fin N` and `Fin d`. The exact index swap must be shown.
- **Current gate:** G1 project build PASS; G2 contract compile FAIL. No theorem statement weakened, no `sorry` or axiom added, and no physical or video-system qualification follows from this run.
