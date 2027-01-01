# EIS-REPRO-001 — Hosted Lean reproduction

**Status:** Draft execution staging. The archive must be added before this workflow can run.

## Required input

Upload the exact file `repro-001.zip` to this directory:

`reproduction/EIS-REPRO-001/repro-001.zip`

Expected outer archive SHA-256:

`5aba6b486c008fb8f8f4e475b581841ec955339cc6491d2476565b05158a9f79`

The workflow refuses a different archive. The archive's own `SHA256SUMS` and `setup.sh` then verify the internal package and reconstruct the exact source commits in an isolated workspace.

## What CI runs

- Build A / PhysTianLib — Lean 4.36.0, no Mathlib.
- Build A / TianKKA — Lean 4.36.0, no Mathlib.
- Build B / EISKKA — Lean 4.35.0, pinned Mathlib and Physlib.
- Source forbidden-construct checks and compiled axiom audits from the package scripts.
- Lean kernel replay; nanoda replay where declared by the scripts.
- The EISKKA theorem-statement comparison against the as-committed upstream history.

Each project writes its own evidence log. CI preserves the logs and status summary even when a build fails.

## Evidence boundary

The author-run rehearsal in the archive is not independent reproduction. A hosted Actions pass is a separate reproducibility result for the exact archived source and runner. It is not physical validation, Tian chip replication, model-quality qualification, or energy evidence.

Do not edit the archive in place. A changed package requires a new archive digest and a new reproduction record.
