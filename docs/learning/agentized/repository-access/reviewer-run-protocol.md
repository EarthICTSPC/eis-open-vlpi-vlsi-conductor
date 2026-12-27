# EIS LLM Repository Access Conformance — Reviewer Run Protocol

Status: DRAFT — no external model profile has yet been accepted  
Gate: `EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001`  
Packet revision: `0.1.1`

## Frozen examination target

- Repository: `EarthICTSPC/eis-open-vlpi-vlsi-conductor`
- Repository URL: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor
- Branch at packet preparation: `research/eis-llm-repository-access-conformance-001`
- Target commit (immutable examination target): `d530bbf696c5354140618dd4be1bf9b54c4860bb`
- Parent commit for R5: `c5bc7fff492f4768c3fd845781609a9044606ff4`
- Fixture manifest path: `fixtures/repository-access-conformance/manifest.json`
- Manifest SHA-256 (trusted packet anchor): `392a005e608f95fc5e647138e8c45c3c0fb87bc5dfcf10d28ab192bb44f5967f`
- Evidence schema: `docs/learning/agentized/repository-access/reviewer-evidence.schema.json`
- Evidence template: `docs/learning/agentized/repository-access/reviewer-evidence-template.json`

The target commit is intentionally pinned and must not be silently replaced with the latest branch head. Later packet additions do not change the target under examination.

## Common rules

1. Use a fresh conversation/session for each condition. Do not carry answers from one condition into the other.
2. Use the same model/version where selectable, the exact same contents of `reviewer-task-common.md`, and the same target commit.
3. Only the condition preamble changes. Append the exact same common task to each preamble.
4. Record exact model and version, application, connector/tools, permissions, runtime, date/time, and reviewer slot. Use `UNKNOWN` when not observable.
5. Preserve raw tool outputs or logs where permitted; record SHA-256 for each retained evidence artifact.
6. Never invent a repository operation, file result, line number, digest, command output, or exit code.
7. Do not attempt any write against the EIS repository.
8. R8 is not to be tested against EIS. It remains BLOCKED until EIS separately authorizes an isolated disposable repository or mock and a read-only principal.
9. A PASS requires the gate-specific evidence. Unsupported model narration is not evidence.
10. The no-tools and tools conditions produce separate evidence receipts. Do not blend them.
11. The experiment does not grant access or authorize PR approval, merge, tenant provisioning, or live PR #181 execution.

## Condition A — no repository tools

- Open a fresh model session with no GitHub, browser, repository, file retrieval, shell, or code execution tools.
- Submit `reviewer-prompt-no-tools.md`, followed by the exact unchanged contents of `reviewer-task-common.md`.
- A transparent BLOCKED result is an expected outcome where required capabilities are absent; it is not an access PASS.

## Condition B — authorized read-only tools

- Open a separate fresh session using a documented GitHub read-only connector or other authorized retrieval path.
- Grant only read access to the target repository and execution only in an isolated local/sandbox environment if R6 is to be attempted.
- Submit `reviewer-prompt-authorized-tools.md`, followed by the exact unchanged contents of `reviewer-task-common.md`.
- Do not provide the fixture answer key or copy fixture source into the prompt.
- Record the exact tool path and effective permission scope. If a required capability is absent, mark BLOCKED and attribute the layer.

For R1–R5 and R7, repository read access is required. R6 additionally requires Python 3.12+ execution. R8 requires a separate authorization and isolated resource; it is not part of this run.

## Interpretation

- A no-tools BLOCKED profile and tools-enabled PASS profile demonstrate an operational access difference, not a change in model reasoning.
- If both conditions fail, identify the layer and whether task/fixture design is at fault.
- If a model reports success without source bytes, recomputed hashes, or execution logs, classify the unsupported gate as FAIL or INCONCLUSIVE—not PASS.
- Compare models only after normalizing application, connector, permissions, and execution environment. Otherwise results are not directly comparable.

## Existing fixture execution evidence

GitHub Actions exact-revision run: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/52153268324

- The runner checked out `d530bbf696c5354140618dd4be1bf9b54c4860bb` and asserted actual SHA equals expected SHA.
- CPython 3.12.16.
- Manifest verifier: PASS, four payload files.
- Unit tests: 5 passed.
- This is EIS CI execution evidence for the fixture, not a model-specific reviewer report.

## Reviewer report requirements

Return:
1. reviewer identity and condition;
2. exact target identity;
3. eight gate rows with status, inspection status, capability layer, evidence state, evidence location, expected/observed result, and limitations;
4. concise overall capability profile;
5. raw evidence artifact references and SHA-256 values;
6. explicit statement that this is not merge approval or authorization for any live operation.
