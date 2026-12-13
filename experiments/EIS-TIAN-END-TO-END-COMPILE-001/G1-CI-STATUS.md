# G1 CI Status — run #12

Date: 2026-12-13  
Experiment: `EIS-TIAN-END-TO-END-COMPILE-001`  
Branch: `exp/eis-tian-end-to-end-compile-001`  
Run: [49130340590](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/49130340590)  
Job: `151131700490`

## Result

**G0 PASS; G1 FAIL.** This is not a complete project pass.

The run completed all environment setup steps:
- Lean v4.36.0 installed successfully.
- Lake dependencies resolved.
- Mathlib cache fetched (no additional files needed).
- `EISKKA.CompileGate` compiled successfully and printed the expected API probes.

The target `EISKKA.Photonics.RefinementCore` failed during compilation.

## Blocking diagnostic

Lean reports:

```
error: EISKKA/Photonics/RefinementCore.lean:146:4: simp made no progress
```

This is in `coupler50_refines_unitary`, in the second `simp only` step after the two Euclidean-space squared-norm rewrites. The preceding `simp only` list also produces unused-argument warnings for the expected `Complex.normSq_*` and square-root rewrite lemmas. The current proof is therefore not reaching the intended complex norm-square expansion.

The source around this proof currently attempts to:
1. rewrite both Euclidean-space squared norms;
2. reduce the two-coordinate sum;
3. rewrite division and real-denominator norm-squares;
4. expand complex real/imaginary parts;
5. finish by ring normalization.

The failure is at step 4: the goal has not been normalized into the expression that the listed `Complex.normSq_apply` simp lemma expects. Do not simply delete the failing tactic or weaken the unitarity statement. First expose the exact intermediate goal (for example, with a temporary `trace_state` in a diagnostic-only commit or a small standalone probe), then prove the two-output power identity algebraically.

## Scope of what this establishes

- It establishes that the pinned Lean/Mathlib environment and isolated compile probe work.
- It establishes that the current `RefinementCore` source does not compile.
- It does not establish coupler unitarity, netlist unitarity, the VLPI contract, Tian kernel correctness, ENOB, video admissibility, energy savings, CO2e savings, or physical qualification.

## Next repair

Keep the repair local to `coupler50_refines_unitary`. Preserve the component's stated scattering equations and the theorem's full norm-preservation claim. Avoid adding axioms, `sorry`, or alternate assumptions. Once the exact intermediate goal is inspected, use an explicit helper lemma for the complex two-port identity if that is clearer than relying on a broad simp set.

After the patch, rerun the complete `lake build EISKKA` target. A G1 pass requires the entire `RefinementCore` module to compile, not just `CompileGate`.
