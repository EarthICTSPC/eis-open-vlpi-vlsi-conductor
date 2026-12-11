# EIS-KIMINA-LEAN-INTEGRATION-001

## Milestone 1 — Lean 4.36.0 Kimina Server compatibility smoke test

**Purpose:** determine whether the upstream Kimina Lean Server can be built and run against the exact Lean/Mathlib version used by EIS Physlib.

### Frozen compatibility target

- Lean toolchain: `leanprover/lean4:v4.36.0`
- Mathlib: `leanprover-community/mathlib4`, release branch `v4.36.0`
- REPL: `leanprover-community/repl`, release branch `v4.36.0`
- Kimina Lean Server: `project-numina/kimina-lean-server`
- Server source commit: `fb2393de3461db35eda4c714e3fd21187e92ec90`

The workflow records the resolved Mathlib and REPL commit SHAs, not just their branch names. The EIS Physlib reference is `EarthICTSPC/physlib` `master`, whose `lean-toolchain` and `lakefile.toml` both specify v4.36.0.

### Acceptance tests

1. Server starts and `GET /health` returns `{"status":"ok"}`.
2. A known-good theorem is accepted with no Lean errors and no `sorry`.
3. A deliberately false theorem is rejected with a Lean error (the HTTP request itself succeeds).
4. Two independent asynchronous HTTP requests run simultaneously:
   - server configured for two REPL workers;
   - each request executes `#eval IO.sleep 1800`;
   - responses identify two distinct REPL UUIDs;
   - per-request Lean execution durations and total wall time demonstrate overlap.

The concurrency check is based on observed execution, not package imports, API availability, or merely concurrent request submission.

### Evidence

GitHub Actions archives:
- resolved upstream source SHAs and Lean/Lake versions;
- Kimina setup/build logs;
- server startup log;
- health, valid theorem, invalid theorem, and concurrency results;
- the JSON smoke-test report.

### Explicit exclusions

- No Kimina-Prover model is downloaded or invoked.
- No training, fine-tuning, or GPU usage.
- No changes to Physlib, its open PRs, or their branches.
- No production endpoint, credentials, or persistent service deployment.
- A green smoke test demonstrates server compatibility and request-level concurrency only. It does not qualify a proof-generation model or establish formal correctness beyond Lean's own checking of submitted snippets.

### Next gate

Only after this milestone passes should EIS connect a small Kimina-Prover model to a separately approved Physlib theorem. Every generated candidate must still be checked by the pinned Lean 4.36.0 environment and the full Physlib GitHub Actions build; human author certification remains required.
