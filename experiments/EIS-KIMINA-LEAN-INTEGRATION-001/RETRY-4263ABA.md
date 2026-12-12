# Retry note — commit 4263aba

This note records the corrected REPL preflight evidence path.

The workflow writes the REPL JSON to:
`$GITHUB_WORKSPACE/build/kimina/repl-preflight.json`

The Python validation now reads that same absolute workspace path. This commit exists only to trigger the isolated compatibility smoke workflow on this branch.

Acceptance gates remain unchanged:
1. Lean 4.36.0 and Mathlib setup.
2. Direct REPL preflight returns valid JSON.
3. Kimina server health check.
4. Valid theorem accepted.
5. Deliberately false theorem rejected.
6. Two independent async requests demonstrate measured overlap and distinct REPL workers.

No Physlib, KKA, or VLPI contracts are modified. No model inference, paid simulation, PR, or merge is authorized by this experiment.
