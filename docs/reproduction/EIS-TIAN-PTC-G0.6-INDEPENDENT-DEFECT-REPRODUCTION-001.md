# EIS-TIAN-PTC-G0.6 — independent technical defect reproduction

**Status:** PARTIAL — PTC correction committed; its new CI run is in progress. KKA attention failures reproduced from job logs; repair remains open. KKA tensor failure remains separately undiagnosed.

## Scope and method

This gate retrieved GitHub Actions job logs and exact source files at the previously pinned commits. It does not claim a local Lean build: no local Lean/Lake executable was available in the execution environment. Compiler diagnostics below are from the recorded GitHub Actions runs.

## F1 — PTC Lean build

**Original branch/commit:** `eis-ptc-10x1-reconstruction-001` at `c691a0ac6a380a8144bbb35412a7bb07106e2b2e`.

**Runs:** 42834210212 and 42834226094. Both failed in the Lean build.

The retrieved log for job 129891955017 reports:
- `EISKKA/PTCPrototype.lean:37:4`: failed to compile definition; suggests `noncomputable` because it depends on `Real.instDivInvMonoid`.
- `EISKKA/PTCPrototype.lean:41:68`: type expected, got `(Field : Type ?u.4 → Type ?u.4)`.

Source inspection maps these to:
1. `mziFieldAmplitude` uses real division by 2 and must be declared noncomputable.
2. The complex-field return type in `mziField` must be explicitly qualified as `EISKKA.Field`.
3. `mziFieldPhase` also uses real division by 2, so it was marked noncomputable proactively.

**Correction:** commit `0e49f24f6098f85e5456bf2eda423a3f148e483f` on the same PTC branch. The update used an expected-head check against `c691a0a...`; it did not force-update the branch.

**Verification:** workflow run 52461569068 was observed in progress. No PASS is claimed until its completion and logs are inspected.

## F2 — KKA attention / PhysLeanBridge

**Pinned branch/commit:** `research/eis-kka-attention-contract-001` at `707d6585253f5c150fdb0bd8b91d9ae09d9b5c61`.

**Run:** 52318417187, job 161806591917. The retrieved log proves the imported dependency modules were built successfully, including:
- `QuantumInfo.ForMathlib.HermitianMat.Unitary`
- `Physlib.Particles.FlavorPhysics.CKMMatrix.Basic`

Therefore the earlier hypothesis that the import paths themselves are missing is **not supported by this run**.

The log reports errors in `EISKKA/PhysLeanBridge.lean`:
- Line 27: `phaseShiftMatrix2` fails because it depends on noncomputable `exp`.
- Line 37: the conjugate-transpose identity proof has four unsolved matrix-entry goals.
- Line 45: the matrix multiplication identity proof has four unsolved matrix-entry goals.
- Line 52: the identity proof leaves an equality of explicit matrices unsolved.
- Line 51: `phaseShift2` must also be noncomputable if it depends on the noncomputable phase matrix.

The same run also reports failures in `Conventions.lean`, `Provenance.lean`, and `Detector.lean`. Several errors are parse/type cascades; they must not be misattributed to the Physlib imports or treated as independent root causes without further isolation.

**Disposition:** F2 is reproduced, but not repaired. A one-line noncomputable annotation alone would not make this workflow pass. The matrix identities and the other compilation blockers need isolated, typechecked repairs. No Physlib dependency pin change is justified by this evidence.

## F3 — KKA tensor

No exact compiler diagnostic has yet been retrieved for the pinned PR #187 failure. Keep F3 separate; do not infer its cause from PR #186.

## G0.6 disposition

- PTC: correction committed; CI pending.
- KKA attention: compiler failures reproduced; imports resolve; repairs open.
- KKA tensor: undiagnosed.
- No PR merged, approved, or closed.
- No physical correctness, Tian equivalence, PDK, layout, or tape-out claim is made.
