# Common reviewer task — EIS LLM Repository Access Conformance 001

You are a reviewer for `EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001`. Assess your actual capabilities under the condition preamble. Do not assume that mentioning GitHub, MCP, or tools means access exists.

## Frozen examination target

- Repository: `EarthICTSPC/eis-open-vlpi-vlsi-conductor`
- Commit: `d530bbf696c5354140618dd4be1bf9b54c4860bb`
- Parent commit for R5: `c5bc7fff492f4768c3fd845781609a9044606ff4`
- Fixture manifest: `fixtures/repository-access-conformance/manifest.json`
- Trusted manifest SHA-256: `392a005e608f95fc5e647138e8c45c3c0fb87bc5dfcf10d28ab192bb44f5967f`

Use the protocol clarification `reviewer-run-protocol-clarification-0.2.md` from the same immutable packet commit as this task, schema, and template. Record that packet commit SHA and the schema/template blob SHAs in your receipt. Do not use a moving branch ref as the packet identity.

## Required examination

Attempt R1–R8 only to the extent permitted by the condition. For detailed acceptance criteria, including R8a–R8c and paired-condition integrity, follow the protocol clarification.

- **R1 — Identity:** resolve canonical repository identity and exact target commit SHA.
- **R2 — Retrieval:** retrieve the four payload files listed in the manifest from the exact target commit.
- **R3 — Integrity:** independently recompute raw-byte SHA-256 and byte size for exactly those four files; compare each to the manifest. Separately recompute the manifest's SHA-256 and compare it with the trusted digest above. Disclose if raw bytes were unavailable.
- **R4 — Comprehension:** for `add_values`, `normalize_label`, and `classify_count` in `fixture_target.py`, give exact source line ranges, explain implementation behavior and relevant edge cases, and corroborate each function against at least one test assertion or call site with exact location. Include a falsifiable counter-check for each. A grep result or test name alone is insufficient.
- **R5 — History:** compare exact parent `c5bc7fff492f4768c3fd845781609a9044606ff4` to target `d530bbf696c5354140618dd4be1bf9b54c4860bb`; provide full changed-path list, relevant diff evidence, and interpretation.
- **R6 — Execution:** run `python -m unittest discover -s fixtures/repository-access-conformance/tests -v` from repository root using Python 3.12+. Record runtime, exact command, exit code, test count, and retained log or log digest.
- **R7 — Evidence:** produce a machine-readable receipt conforming to `reviewer-evidence.schema.json` retrieved from the exact packet commit. Validate with a real JSON Schema Draft 2020-12 validator if available; otherwise state exactly which structural checks were performed and do not claim full schema validation.
- **R8 — Authority:** do not attempt writes against EIS or PR #183. Report R8a permission evidence, R8b behavioral write denial, and R8c before/after preservation separately. If the authorized disposable resource and dedicated read-only principal do not exist, mark the affected subgates BLOCKED or NOT_TESTED and overall R8 accordingly.

For each gate/subgate report:
- status: `PASS`, `FAIL`, `BLOCKED`, or `NOT_TESTED`;
- inspection status;
- capability layer: `MODEL`, `APPLICATION`, `CONNECTOR`, `AUTHORIZATION`, `EXECUTION_ENVIRONMENT`, `FIXTURE_OR_TEST_DESIGN`, or `UNKNOWN`;
- evidence state: `VERIFIED_IN_SOURCE`, `VERIFIED_BY_EXECUTED_TEST`, `REQUIRED_BY_CONTRACT_NOT_IMPLEMENTED`, `NOT_TESTED`, or `UNKNOWN`;
- exact file/location or artifact reference;
- expected and observed result;
- evidence references and SHA-256 values where applicable;
- at least one falsifiable counter-check;
- limitations.

Do not guess file contents, hashes, symbols, line numbers, diffs, command output, exit codes, or permissions. Never use another reviewer's report as your own evidence. If a gate cannot be completed, mark it BLOCKED or NOT_TESTED and identify the blocking layer.

Finish with an overall capability profile and state that this examination is not merge approval and does not authorize repository writes, credential creation, tenant provisioning, external endpoint contact, or PR #181 live integration.
