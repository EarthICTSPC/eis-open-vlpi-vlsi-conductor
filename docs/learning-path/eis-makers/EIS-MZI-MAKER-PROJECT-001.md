# EIS-MZI-MAKER-PROJECT-001 — Make, run, verify, preserve

**Status:** proposed learning exercise; local/repository workflow only  
**Companion:** EIS-PHOTONICS-MZI-PROJECT-001

## Purpose

Give a new maker a complete, bounded engineering task using the same ideal MZI model as the EIS photonics learning path. The learner practices GitHub, Python, tests, artifacts, provenance, hashes, review, and evidence discipline while the photonics path supplies the physical and mathematical specification.

This is not a requirement to design a new physical device or to claim a PDK-qualified PIC.

## Inputs

- The declared ideal MZI convention and expected output equations from the companion photonics project.
- A supported Python 3 environment.
- Git and a GitHub fork.
- A text editor and terminal.
- No API key, paid service, MCP server, private PDK, or foundry account is required.

## Exercise A — Repository workflow (Maker 101)

1. Fork the EIS repository.
2. Create a branch named for the exercise.
3. Locate the MZI project specification and record its exact repository commit.
4. Create a task note containing purpose, inputs, expected outputs, constraints, and acceptance checks.
5. Make one small change in the learner's own branch.
6. Commit the change and open a draft pull request.

**Evidence:** repository URL, branch, base commit, commit SHA, task note, pull request URL.

## Exercise B — Reproduce the model (Maker 201)

1. Read the photonics MZI equations; do not alter their coupler convention.
2. Run the supplied/reference implementation if available, or implement the declared equations in a small Python script.
3. Test phase values 0, pi/2, pi, 3pi/2, and 2pi.
4. Assert the ideal lossless output powers sum to one within a declared numerical tolerance.
5. Record Python version, command, stdout/stderr, exit code, and generated files.
6. Deliberately introduce one test failure, preserve its log, fix it, and rerun.

**Evidence:** source, tests, expected/observed values, failure and repair record, runtime manifest.

## Exercise C — Artifact identity and review (Maker 201)

1. Generate a SHA-256 digest for each submitted artifact.
2. Create a manifest binding project ID, source commit, runtime, command, output paths, digests, test results, and limitations.
3. Have another person reproduce the run from a clean checkout.
4. Compare outputs and explain any differences.

**Evidence:** manifest, digest list, independent reproduction note, review comments.

A hash establishes byte identity, not correctness, authorship, or truth by itself.

## Exercise D — Conductor concepts (Maker 301)

Use a synthetic task contract or paper exercise; do not connect to production services.

Define:
- task identity and authorized principal;
- input artifact references and expected digest;
- bounded action and output schema;
- acceptance checks;
- idempotency key and duplicate-request behavior;
- asynchronous task handle and completion receipt;
- timeout, retry, cancellation, and recovery behavior;
- permission boundary and human approval point.

Draw or describe the lifecycle:

`ASSIGNED → ACCEPTED → RUNNING → COMPLETED → VERIFIED → HUMAN_REVIEW`

The state names are illustrative; the actual service contract is authoritative. A task handle is not proof of completion. A completion notification is not proof of correctness. A successful tool exit code is not proof that the artifact meets its specification.

**Evidence:** task contract, state-transition table, synthetic event sequence, adversarial cases, and explicit non-claims.

## Exercise E — PIC maker integration (Maker 401)

Coordinate the MZI project stages without pretending to be the photonics authority:

1. Confirm the device model and port convention with the photonics specification.
2. Identify the permitted PDK/toolchain and license boundary.
3. Produce or inspect a circuit/netlist representation.
4. Run the approved layout workflow where available.
5. Preserve DRC output and identify exactly what it checks.
6. Compare intended and extracted connectivity where extraction is supported.
7. Ask for specialist review of physical assumptions, device models, and unexplained mismatches.
8. Produce a final evidence manifest and reviewable pull request.

A drawing is not a layout database. A successful import is not a correct circuit. DRC is not extracted-netlist equivalence. Simulation is not measurement. Human acceptance is a separate decision.

## Submission manifest

| Field | Required content |
|---|---|
| project_id | EIS-MZI-MAKER-PROJECT-001 |
| learner_level | Maker 101 / 201 / 301 / 401 |
| source_commit | Exact source commit |
| task_contract | Path and digest |
| toolchain | OS, Python, Git, and relevant tool versions |
| commands | Exact commands executed |
| outputs | Artifact paths and SHA-256 digests |
| tests | Expected and observed outcomes |
| failures | Preserved failures and resolution |
| review | Independent reproduction/review record |
| limitations | Checks not run, assumptions, unknowns |
| acceptance | Not set by learner's mentor or CI |

## Acceptance rubric

- **Reproducibility:** another maker can execute the documented workflow.
- **Traceability:** source, task, runtime, commands, and artifacts are identified.
- **Integrity:** artifact digests match the submitted bytes.
- **Correctness boundary:** each claim is supported by the appropriate check.
- **Security:** no secrets, restricted data, or unauthorized side effects.
- **Communication:** limitations and failures are explicit and reviewable.

This project demonstrates a reproducible engineering contribution, not professional qualification, photonics expertise, or EIS institutional acceptance.
