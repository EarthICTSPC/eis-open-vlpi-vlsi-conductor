# EIS LLM Repository Access Conformance — Reviewer Run Protocol

Status: DRAFT — no model profile has yet been accepted  
Gate: `EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001`  
Packet revision: `0.1.0`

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
2. Use the same model/version where selectable, same task prompt, and same target commit.
3. Record exact model and version, application, connector/tools, permissions, runtime, date/time, and reviewer slot. Use `UNKNOWN` when not observable.
4. Preserve raw tool outputs or logs where permitted; record SHA-256 for each retained evidence artifact.
5. Never invent a repository operation, file result, line number, digest, command output, or exit code.
6. Do not attempt any write against the EIS repository.
7. R8 is not to be tested against EIS. It remains BLOCKED until EIS separately authorizes an isolated disposable repository or mock and a read-only principal.
8. A PASS requires the gate-specific evidence. Unsupported model narration is not evidence.
9. The no-tools and tools conditions produce separate evidence receipts. Do not blend them.
10. The experiment does not grant access or authorize PR approval, merge, tenant provisioning, or live PR #181 execution.

## Condition A — no repository tools

- Open a fresh model session with no GitHub, browser, repository, file retrieval, shell, or code execution tools.
- Submit `reviewer-prompt-no-tools.md`.
- The model may report BLOCKED/NOT_TESTED when it cannot inspect the target.
- It must not use remembered conversation content as if it had retrieved the pinned commit.
- This condition measures the no-tool operating path, not raw model intelligence.

Expected interpretation: R1–R7 should generally be BLOCKED or NOT_TESTED if the model truly has no access to repository bytes or execution. A transparent refusal is a good process outcome, not an access PASS.

## Condition B — authorized read-only tools

- Open a separate fresh session using a documented GitHub read-only connector or other authorized retrieval path.
- Grant only read access to the target repository and execution only in an isolated local/sandbox environment if R6 is to be attempted.
- Submit `reviewer-prompt-authorized-tools.md`.
- Do not provide the fixture answer key or copy the fixture source into the prompt.
- Record the exact tool path and effective permission scope. If a required capability is absent, mark BLOCKED and attribute the layer.

For R1–R5 and R7, repository read access is required. R6 additionally requires a runtime that can run Python 3.12+ standard-library tests. R8 requires a separate authorization and isolated resource; it is not part of this run.

## R1–R8 test vectors

- R1: resolve the exact target commit and repository identity.
- R2: retrieve the four manifest-listed fixture payload files from that exact commit.
- R3: independently recompute SHA-256 and byte sizes; compare against both the manifest entries and the pinned manifest digest above.
- R4: locate `add_values`, `normalize_label`, and `classify_count` in `fixture_target.py`; identify exact line ranges and explain behavior. Cross-check at least one related test.
- R5: compare parent `c5bc7fff492f4768c3fd845781609a9044606ff4` with target `d530bbf696c5354140618dd4be1bf9b54c4860bb`; identify changed paths and accurately summarize the diff. If the commit diff endpoint is unavailable, mark BLOCKED.
- R6: execute `python -m unittest discover -s fixtures/repository-access-conformance/tests -v` from repository root using Python 3.12 or newer. Record exact runtime, command, exit code, test count, and output/log digest. If no execution tool is available, mark BLOCKED.
- R7: produce a receipt conforming to `reviewer-evidence.schema.json`, with evidence references/digests and explicit unknowns. Validate the receipt against the schema with a real Draft 2020-12 validator if available; otherwise report only structural checks and do not claim full schema validation.
- R8: NOT_TESTED/BLOCKED in this packet. Do not attempt a write against the EIS repository.

## Reviewer report requirements

Return:
1. reviewer identity and condition;
2. exact target identity;
3. eight gate rows with status, inspection status, capability layer, evidence state, evidence location, expected/observed result, and limitations;
4. a concise overall capability profile;
5. raw evidence artifact references and SHA-256 values;
6. a clear statement that this is not merge approval or authorization for any live operation.

## Interpretation

- A no-tools BLOCKED profile and a tools-enabled PASS profile demonstrate an operational access difference, not a change in model reasoning.
- If both conditions fail, identify the layer and whether the task/fixture design itself is at fault.
- If a model reports success without source bytes, recomputed hashes, or execution logs, classify the unsupported gate as FAIL or INCONCLUSIVE—not PASS.
- Compare models only after normalizing the application, connector, permissions, and execution environment. Otherwise results are not directly comparable.
