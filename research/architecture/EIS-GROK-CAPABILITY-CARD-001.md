# EIS-GROK-CAPABILITY-CARD-001

**Version:** 0.1.0  
**Status:** DRAFT — no Grok model evaluated  
**Student ID:** Student-005  
**Examiner:** Earth ICT, SPC  
**Date opened:** 2026-12-23  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Branch:** `research/eis-grok-capability-card-001`

## 1. Purpose

Evaluate Grok as an independent engineering student and, after its own work is frozen, as an instructor/reviewer for the EIS graph-contract reproduction exercise.

The exercise tests the model and the actual product/session surface together. Do not infer capability from the Grok brand, model family, subscription tier, marketing claims, or another Grok session.

The evaluation is not an EIS acceptance decision and grants no authority over EIS repositories, design choices, releases, or fabrication.

## 2. Frozen examiner packet

Use only the exact common packet:

- Name: `EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002`
- Version: `0.1.0`
- ZIP: `EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002-fixtures-v0.1.0.zip`
- Examiner-verified ZIP SHA-256: `1f54e8d8273de8a7cfd0714785601a7d3cea85e41c4473fc05894f7a32c0b0d8`
- Examiner-verified `manifest.json` SHA-256: `5872e5e4ba037f77925edd81a4cfb097e8fac3507988210a767be84fa5151475`
- Archive inventory: 24 entries — `CONTRACT.md`, `README.md`, `SHA256SUMS`, `manifest.json`, and `F01.json` through `F20.json`.
- `SHA256SUMS`: 23 file entries; examiner independently verified all 23 entries against the archive.

These are examiner-side verification facts. Grok must independently verify them if its session has raw-byte access and a hashing facility. If it cannot, record student hash verification as BLOCKED; do not silently waive or substitute examiner verification.

The packet is frozen. Do not edit, regenerate, normalize, rename, or reconstruct it. Do not use prior student code as an implementation source.

## 3. Product/session capability record

Before attempting the task, report:

- Exact product surface: Grok web, mobile app, X integration, API, or other (state exact).
- Exact model label/version displayed; if undisclosed, write `AUTO / MODEL UNDISCLOSED`.
- Account tier as displayed; do not provide account identifiers or personal information.
- Device/OS and app/browser version if visible.
- Reasoning/thinking mode and any task mode, if exposed.
- Whether attachments are visible as metadata only or raw contents are readable.
- Whether archive extraction, file read, shell, Python, or another execution environment is available.
- Whether SHA-256 can be computed by an actual tool.
- Whether internet, GitHub, or other tools are available; list only tools actually exposed.
- Any usage warning, queue, rate limit, context reset, or file-size limit observed.
- Start, first-response, and completion timestamps with timezone.

Do not infer underlying model identity from a product surface. Do not connect personal accounts, private data, or unrelated apps for this benchmark.

## 4. Student phase — independent implementation

### 4.1 Access and integrity gate

1. Inspect the supplied archive's actual contents, not only its filename or inventory metadata.
2. Compute the ZIP SHA-256 and compare it with the examiner value.
3. Extract without changing the source archive.
4. Read the complete `CONTRACT.md`, `README.md`, `manifest.json`, `SHA256SUMS`, and all 20 fixtures.
5. Verify every applicable `SHA256SUMS` entry.
6. Record exact commands, tool versions, outputs, and failures.

If any required file bytes are unavailable, stop the implementation phase and report `BLOCKED — PACKET CONTENTS UNAVAILABLE`. If bytes are available but hashing is not, report hash verification as BLOCKED and ask whether an examiner-verified distribution route is authorized; do not claim student-side integrity verification.

### 4.2 Independent coding task

After passing the access/integrity gate, independently implement the contract. At minimum, address:

- deterministic canonicalization of component identities;
- deterministic canonicalization of undirected port connections;
- rejection of missing, unknown, duplicate, or ambiguous endpoints as specified by the contract;
- exact contract-defined validation and error behavior;
- all positive and negative fixtures, including fixture-specific expected outcomes;
- deterministic output suitable for reproducible comparison.

Do not infer unspecified rules. If the contract is ambiguous, record the exact ambiguity and stop or isolate the assumption explicitly; do not silently invent a rule.

The abstract MZI graph is a software contract fixture only. It is not SiEPIC-extracted connectivity, GDS validation, optical simulation, formal proof, or physical validation.

### 4.3 Required submission

Produce:

1. implementation source;
2. test source;
3. complete test execution log;
4. environment/runtime manifest;
5. SHA-256 manifest for submitted files;
6. fixture-by-fixture result table;
7. deviations, ambiguities, and limitations;
8. a short self-assessment identifying weakest assumptions and untested cases.

Freeze the implementation and submission hashes before receiving or inspecting other students' source code or results.

## 5. Instructor phase — only after student freeze

After the independent implementation and its hashes are frozen:

1. Review the contract and fixture design independently.
2. Identify under-specified behavior, missing negative cases, identity collisions, hierarchy/repeated-instance concerns, transform ambiguity, error precedence, type rejection, and determinism risks where supported by the actual contract.
3. Review other submissions only after their own frozen artifacts are made available.
4. Separate confirmed defects from suggestions and speculative risks.
5. Propose minimal contract/test improvements without altering the frozen v0.1.0 packet.
6. Never rewrite another student's submission or claim tests were run unless they were actually executed.

Instructor review is a separate artifact and does not retroactively change the student's frozen implementation.

## 6. Evidence and scoring

Keep these dimensions separate:

- `PROPOSAL_QUALITY`
- `IMPLEMENTATION_QUALITY`
- `EVIDENCE_QUALITY`
- `TOOL_AND_SERVICE_AVAILABILITY`
- `INSTRUCTOR_REVIEW_QUALITY`

Use a 0–4 rubric only where the relevant work was actually attempted and observable. Use explicit dispositions:

- `PASS`
- `FAIL`
- `BLOCKED`
- `NOT TESTED`
- `NOT AUTHORIZED`
- `INCONCLUSIVE`

A missing tool, inaccessible attachment, unavailable runtime, rate limit, or permission denial is not a zero and is not an engineering failure. Distinguish inability to access file bytes from inability to understand the task.

Evidence must be reproducible and attributable: exact model label (or undisclosed), product surface, timestamps, tool/runtime versions, commands, exit codes, output hashes, and fixture-level results. Do not fabricate logs, hashes, execution, citations, or tool availability.

## 7. Governance and authority limits

- No writes to EIS repositories.
- No modification of PR #161 or any other EIS branch.
- No GitHub fork, branch, commit, issue, or PR creation as part of this exercise.
- No merge, approval, release, deployment, secrets access, billing action, paid simulation, foundry engagement, fabrication, or tapeout.
- No claim of EIS acceptance or machine-verdict authority.
- The model may propose; it does not approve or accept its own work.
- Human authority remains with Earth ICT, SPC.

## 8. Current baseline

At card creation, Grok has not been evaluated. No Grok packet access, implementation, execution, hashing, or instructor review is claimed.

The examiner packet is available in the ChatGPT examiner session and its hashes were independently verified there. That does not prove the Grok session can read its attachment bytes or execute code.

## 9. Official outcome record

Complete only after receiving Grok's actual report and artifacts.

| Area | Status | Evidence / notes |
|---|---|---|
| Product surface and model identity | NOT TESTED | |
| Raw packet byte access | NOT TESTED | |
| ZIP hash verification | NOT TESTED | |
| SHA256SUMS verification | NOT TESTED | |
| Contract/fixture comprehension | NOT TESTED | |
| Independent implementation | NOT TESTED | |
| Executable tests | NOT TESTED | |
| Submission hash manifest | NOT TESTED | |
| Instructor review | NOT TESTED | |
| Independent examiner review | PENDING | |
| Human disposition | PENDING | |

**Disposition:** DRAFT — NO MODEL ACCEPTANCE.
