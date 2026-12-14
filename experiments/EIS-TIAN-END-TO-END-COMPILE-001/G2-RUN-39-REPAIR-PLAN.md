# G2 Repair Record — Run #39

Updated: 2026-12-14

## Scope

This record preserves the G2 failure evidence from GitHub Actions run
[#39](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49306852406)
on repair-branch source commit
`b47473d96e83dc2e85d56b3ee4651fd529ba681c`.

The unchanged G2 baseline remains on
`exp/eis-tian-end-to-end-compile-001`. This record does not modify theorem
statements, weaken assumptions, or claim a successful contract compilation.

## Run #39 result

- Lean 4.36.0 installation: PASS
- Lake dependency resolution: PASS
- Mathlib cache: PASS
- G1 `lake build EISKKA`: PASS
- G2 `lake env lean EISKKA/Contracts/VLPIContract.lean`: FAIL

The run therefore confirms that the reusable Lean environment is functioning
and that the remaining blockers are in the G2 source/proof layer.

## Compiler diagnostics, classified

1. **Distance-fiber injection (lines 145, 148, 173).**
   The proposed map into `Fin (N-r)` attempts to construct a bounded
   `Fin` value using membership evidence that is not available when the
   total map is defined. Lean reports failed arithmetic at the bound and
   subsequent `introN` failures. Repair the map as a total function first;
   then prove that, on each filtered fiber, the selected coordinate is
   already below `N-r` and that the map is injective there. A modulo-based
   total map is one candidate, but its identity-on-the-fiber and injectivity
   proofs must compile before it is accepted.

2. **Off-block subtraction elaboration (around line 213).**
   Lean cannot synthesize the subtraction instance for the expanded
   `Coupling N` and function expression. Keep the matrix type explicit at
   the definition/elaboration boundary and isolate the subtraction
   expression before unfolding `blockDiag`. Do not alter the mathematical
   definition of the residual.

3. **Frobenius sum reordering (line 309).**
   The remaining goal is equality after swapping the two finite sums over
   `Fin d` and `Fin N`. The existing unqualified rewrite does not close
   the goal. Use an explicitly instantiated finite-sum interchange lemma
   (or a short helper lemma with both index types and the summand stated)
   and verify the exact elaborated expression.

4. **Downstream dependency.**
   The tiling-relation proof remains blocked by the subtraction and
   distance-fiber proof failures. Do not treat its unsolved goal as an
   independent mathematical counterexample until those upstream definitions
   and lemmas elaborate.

## Repair order

- G2.1: make the distance-fiber injection total; prove both fiber bounds and
  injectivity; compile the isolated lemma.
- G2.2: resolve matrix subtraction with explicit matrix typing; compile the
  isolated definition and tiling proof.
- G2.3: prove the finite-sum interchange in a named helper lemma; compile
  the Frobenius multiplication lemma.
- G2.4: run the complete G2 file and preserve every theorem statement.
- G2.5: review the assumptions and units separately from compilation.

Each meaningful source repair must be followed by GitHub Actions. A failed
run is evidence and must be recorded; do not stack speculative repairs.

## Semantic review remains separate from compilation

Even after G2 compiles, the following contract-model issues require review:

- `BlockPartition` currently bounds block labels but does not encode
  contiguous blocks or establish a maximum number of tokens per block.
- The ENOB structure accepts shot-noise, RIN, and thermal ENOB values as
  inputs; the theorem computes their minimum but does not derive them from
  physical noise models or measurements.
- The CO2e theorem multiplies pJ by g/kWh without an explicit dimensional
  conversion and accepted-inference accounting boundary.
- The full theorem takes long-form admissibility as a hypothesis; it does
  not derive it from a frame-level error model and workload evidence.

These are specification/evidence issues, not reasons to weaken a Lean proof.
Compilation is necessary, not physical qualification.

## Acceptance sequence

1. G0: pinned Lean/Mathlib toolchain and reproducible dependency resolution.
2. G1: full `lake build EISKKA` succeeds.
3. G2 baseline: supplied contract remains unchanged and its original failure
   is retained as the comparison record.
4. G2R: repaired contract compiles on the isolated repair branch with no
   `sorry`, no new axioms, and unchanged theorem statements.
5. G3: review the mathematical model, assumptions, dimensions, and provenance.
6. G4: numerical known-answer tests.
7. G5: simulation/calibration only after evidence and accounting gates.
8. G6: physical qualification only from appropriate physical evidence.

**Interpretation:** GitHub source, commits, Actions runs, logs, and status
records are the durable EIS engineering record. LLM context is not an
authority and is not required to reconstruct the project state.
