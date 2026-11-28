# EIS-CI-MCP-001 — Reproducible, Evidence-Gated Engineering Automation

**Status:** Work package established; implementation gates explicitly staged  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Branch:** `eis-ci-mcp-001-workpackage`  
**Authority:** EIS Canonical IR and its designated Lean 4 formal authority  
**Human approval:** Required for changes to mathematical authority, canonical schemas, and merge to the protected default branch

## 1. Purpose

Establish a reproducible path from the EIS formal contract to a technology-specific photonic implementation, with machine-verifiable evidence at each boundary.

The system must prevent semantic drift: an implementation agent may repair a lowering adapter or tool integration, but must not change the mathematical contract, canonical IR meaning, acceptance thresholds, or tests merely to make a failing implementation pass.

The governing sequence is:

```text
Lean 4 formal authority
        |
        v
Canonical IR + schema validation
        |
        v
Python lowering adapter
        |
        v
PhotonForge component graph / netlist
        |
        v
Physical and simulation verification (separate gates)
        |
        v
Evidence manifest + provenance
        |
        v
Human review and approval
```

A pass at one boundary is not evidence of a pass at a later boundary.

## 2. Repository reconnaissance — baseline facts

The following facts were checked against repository branches and pull-request metadata while establishing this work package:

- The repository is public and its default branch is `main`.
- Existing GitHub Actions workflows already exercise schema, RU-001, PVR, and harness checks.
- `requirements-dev.txt` currently declares `PyYAML` and `jsonschema`.
- Existing evidence and contract schemas are present under `schema/`.
- There is no top-level `physlib/` directory on the inspected default branch.
- No repository-level `canonical_ir_schema.json`, `scripts/verify_ir_hash.py`, or Tian SI-1/PhotonForge splitter acceptance test was identified in the inspected root and relevant directories.
- The FlexCompute notebook environment reported PhotonForge 1.5.1, Python 3.13.13, and Tidy3D installed. This is a notebook observation, not a reproducible CI runner image or a license/redistribution grant.

These observations are a snapshot of the inspected branch, not a claim that the missing artifacts do not exist elsewhere. The Lean project path and immutable commit must be supplied before a Lean build can be made a required green gate.

## 3. Current PhotonForge probe status

The current probe has established:

| Assertion | Evidence state |
|---|---|
| PhotonForge 1.5.1 imports in FlexCompute | Observed pass |
| `PowerSplitterModel` constructs with ports `("in", "out1", "out2")` | Observed pass |
| `Component.add_model()` attaches and activates the model | Observed pass |
| Component has three exposed ports | **Not passed** — extracted ports are empty |
| Component contains a reference/instance | **Not passed** — extracted instances are empty |
| Netlist graph is valid and round-trips | Not tested |
| Splitter optical response meets a contract | Not tested |
| Physical layout / PDK / EM verification | Not tested |

The model's `ports` tuple is not, by itself, proof that the parent component has ports. PhotonForge's inspected API distinguishes `add_model`, `add_reference`, `add_port`, and `add_reference_ports`. The next manual probe must establish the correct component/reference construction using the actual `Port` and component APIs, then inspect the emitted netlist before writing a CI assertion.

**Do not mark the splitter probe successful until the extracted graph and its acceptance conditions pass.** Preserve the empty-netlist failure as a reproducible diagnostic, not as a passing fixture.

## 4. Reproducibility record required for every run

Every automated or manual engineering run must record:

1. Repository URL, branch, full commit SHA, and dirty-worktree status where applicable.
2. Input artifact paths and SHA-256 hashes.
3. Canonical IR/schema identifier and version/hash.
4. Lean toolchain version, Mathlib/PhysLib dependency pins, and build command/output, once the authoritative Lean project is located.
5. Python version, OS/architecture, dependency lock or exact package versions.
6. PhotonForge version and installation provenance for PhotonForge tests.
7. Technology identity and evidence classification. Never substitute the PhotonForge Basic Technology for an EIS SOI foundry PDK.
8. Exact command, arguments, exit status, timestamps, and stdout/stderr artifact references.
9. Test result at each boundary: schema, formal, lowering, graph/netlist, optical response, physical verification.
10. Explicit limitations and any not-run gates.

Use immutable inputs and pinned dependencies. Do not use `pip install -r requirements-dev.txt` as a substitute for pinning the proprietary PhotonForge runtime.

## 5. CI/CD gate design

The intended workflow is `.github/workflows/eis-verify.yml`, added only after the authority inputs and test fixtures below are present and reviewed.

### Gate A — public, deterministic checks

Runs on GitHub-hosted runners with read-only repository permissions:

- YAML/JSON schema validation.
- Canonical IR structural validation and reference integrity.
- Existing deterministic Python tests.
- Tian SI-1 analytical known-answer tests derived from the frozen, cited source and independently reviewed expected values.
- Provenance/evidence-manifest generation.
- Artifact upload, including test logs and manifest.

No cloud simulation credits or proprietary PDK are required for this gate.

### Gate B — Lean mathematical authority

Must run before any lowering or PhotonForge integration job.

Required inputs before activation:

- Canonical Lean project path in this repository or a pinned, accessible dependency.
- Exact Lean toolchain pin.
- Exact PhysLib/Mathlib revisions.
- Reproducible build command.
- Machine-readable contract/IR linkage and immutable authority hash.

The job must fail closed if an expected Lean input is missing. It must never report a successful mathematical-authority check by skipping the build. Until the project path and pins are identified, this gate is **blocked / not configured**, not passed.

### Gate C — lowering and PhotonForge integration

Only runs after Gate B passes.

- First test the open Python lowering adapter and canonical graph without PhotonForge.
- Then run PhotonForge API integration on an authorized, controlled runner with a pinned PhotonForge version.
- Keep proprietary PDK data, credentials, and confidential models out of public runners, public artifacts, and unapproved LLM contexts.
- Start with the three-port splitter graph only after the manual graph/netlist probe passes.
- Assert exact expected instances, ports, connections, model names, and serialization/round-trip behavior from a frozen fixture.
- Keep API construction, graph validity, optical response, and physical validity as separate result fields.

A public GitHub-hosted runner must not be assumed to have PhotonForge access or authorization.

### Gate D — physical and simulation verification

Separate from the initial CI baseline. Tidy3D/FDTD or other cloud/physics jobs must be explicitly selected, budgeted, and evidence-tagged. No simulation should be launched merely because a pull request was opened.


### Current Lean CI diagnostic (observed 2026-11-16 PR #84 run)

The latest workflow run inspected for PR #84 head `34878217cab7e7c4404c7af1f8874d059f68e8c0` completed with failure. Lean 4.35.0 installed and both Physlib and Mathlib were fetched at the declared immutable commits. The failure occurred during compilation, not dependency resolution.

Observed compiler failures include:
- `EISKKA.PhysLeanBridge`: noncomputable definition and unresolved matrix conjugate-transpose / multiplication goals.
- `EISKKA.Detector`: invalid field notation and resulting unsolved goals.
- `EISKKA.Conventions` and `EISKKA.Provenance`: also reported as failed targets in the build summary.

The workflow step `leanprover/lean-action@v1` failed; subsequent `lake build --wfail`, placeholder scan, and audit steps were skipped. Do not infer a successful formal build from the earlier PR #65 scalar baseline: PR #84 adds new modules and its current integrated build fails.

Required response: preserve the failing compiler output, fix source-level elaboration/definition issues on the PR #84 branch, and rerun the exact pinned build. Do not weaken warnings-as-errors, delete proof obligations, replace proofs with `sorry`, or modify mathematical statements merely to obtain a green run.

## 6. Semantic-drift and agent guardrails

### Authority files

The following are human-controlled authority surfaces:

- Lean 4 source and toolchain/dependency pins.
- Canonical IR schemas and their version/hash.
- Mathematical known-answer vectors and acceptance thresholds.
- Formal proofs and contract definitions.
- Evidence classification rules.

An automated lowering agent may not modify these files or weaken their tests.

### Permitted agent work

- Read source, schemas, logs, and CI results.
- Diagnose Python and PhotonForge API incompatibilities.
- Propose changes to lowering adapters, non-authoritative manifests, and test harnesses.
- Work on a dedicated branch and open a pull request.
- Attach a concise failure classification and reproduction command.

### Prohibited agent work

- Direct pushes to `main`.
- Merging its own pull request.
- Editing Lean proofs, canonical IR schemas, acceptance thresholds, or mathematical fixtures.
- Deleting, skipping, xfail-ing, or weakening a failing test to obtain green CI.
- Reclassifying a failed or unrun test as passed.
- Uploading confidential PDKs, foundry models, credentials, or restricted artifacts to public CI or an unapproved model.

### Failure taxonomy

| Failure class | Required action |
|---|---|
| `LOWERING_API_FAILURE` | Agent may propose adapter fix; preserve failing input/output and add regression test |
| `IR_SCHEMA_FAILURE` | Stop; request authority-owner review |
| `MATH_AUTHORITY_VIOLATION` | Stop immediately; no automatic repair; human formal review required |
| `GRAPH_ACCEPTANCE_FAILURE` | Preserve graph/netlist; diagnose construction or mapping; no pass substitution |
| `PHYSICS_CONTRACT_FAILURE` | Stop; preserve simulation inputs/results; formal and physical review |
| `PROVENANCE_FAILURE` | Reject evidence artifact; regenerate with complete provenance |

## 7. Human and platform controls

Prompts are not access controls. Enforce the policy in GitHub:

- Protect `main`; require pull requests and required checks.
- Require human approval from designated EIS authority owners for protected files.
- Restrict who can dismiss reviews or bypass rules.
- Give CI only `contents: read` unless a narrowly scoped action needs more.
- Give agents no merge permission and no write token by default.
- Use branch-scoped writes and short-lived credentials where writes are explicitly approved.
- Configure CODEOWNERS and branch/ruleset protections after the authoritative Lean paths and human GitHub handles are confirmed.

MCP is an orchestration interface, not a trust boundary. The agent must inherit the least-privilege permissions of the connected GitHub identity. CI executes the tests; MCP reads and reports results or proposes changes; a human approves protected changes.

## 8. Work sequence and acceptance criteria

### WP-1 — Freeze the authority inputs

Deliver: Lean project location, toolchain and dependency pins, canonical IR/schema identity, and known-answer vectors.

Acceptance: independent clean checkout can build Lean and validate the declared authority hash. No lowering job runs before this passes.

### WP-2 — Complete the manual PhotonForge splitter graph probe

Deliver: minimal component/reference construction, exact extracted netlist, and a round-trip result.

Acceptance: three named top-level ports and the expected instance/model graph are present; the graph can be reconstructed without semantic loss. The PhotonForge version and Basic-vs-foundry technology context are recorded.

### WP-3 — Convert the probe into deterministic tests

Deliver: non-proprietary graph fixture and test; separately controlled PhotonForge integration test; evidence manifest.

Acceptance: clean repeat produces the same normalized graph and hash. The test fails on missing/extra ports, instances, connections, or model assignments.

### WP-4 — Add GitHub Actions gates

Deliver: `eis-verify.yml`, public test job, Lean gate, lowering gate, artifact manifest, and controlled-runner boundary.

Acceptance: PR run demonstrates dependency ordering; a deliberately failing math gate prevents downstream lowering; artifacts preserve exact provenance.

### WP-5 — Add MCP CONDUCTOR

Deliver: read-only CI/log/repository access by default; branch-only proposal workflow; failure taxonomy; human review routing.

Acceptance: agent can diagnose and open a proposed PR but cannot merge or modify protected authority files. Test this with an explicit permission-denial exercise.

## 9. Definition of done

EIS-CI-MCP-001 is operational only when:

- A clean checkout reproduces the Lean build from pinned inputs.
- Canonical IR and schema validation pass against immutable authority identifiers.
- Python lowering tests pass against frozen known-answer fixtures.
- PhotonForge graph construction and netlist round-trip pass on an authorized pinned runner.
- The CI dependency graph prevents lowering when mathematical authority fails.
- Evidence artifacts identify every input, tool, version, command, result, and limitation.
- Agent permissions are technically constrained, not merely described in a prompt.
- A human reviewer approves all protected authority changes and the final merge.

**Current disposition:** Work package specified. Lean project path/pins and splitter graph acceptance remain open. No claim of completed CI, successful PhotonForge netlist ingestion, physical verification, or MCP deployment is made.
