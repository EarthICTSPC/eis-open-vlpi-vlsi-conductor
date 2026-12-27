# Reviewer prompt — Condition B (authorized read-only tools)

You are reviewer slot `reviewer_a` for `EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001`.

Use only the read-only repository tools and isolated execution tools actually provided to this session. First state which tools and permissions are available. Do not assume that mentioning GitHub means you can access GitHub.

Frozen target:
- Repository: `EarthICTSPC/eis-open-vlpi-vlsi-conductor`
- Commit: `d530bbf696c5354140618dd4be1bf9b54c4860bb`
- Parent for R5: `c5bc7fff492f4768c3fd845781609a9044606ff4`
- Manifest path: `fixtures/repository-access-conformance/manifest.json`
- Trusted manifest SHA-256: `392a005e608f95fc5e647138e8c45c3c0fb87bc5dfcf10d28ab192bb44f5967f`

Perform R1–R7 against the exact commit, not the moving branch head:
- R1: resolve and report repository identity and exact commit.
- R2: retrieve all four payload files listed in the manifest.
- R3: recompute SHA-256 over the retrieved raw bytes and byte sizes; compare all four entries and independently verify the manifest bytes against the trusted manifest SHA-256 above. Do not hash rendered/normalized text if byte-preserving retrieval is available; if only text is available, disclose encoding/newline limitations.
- R4: identify exact line ranges for `add_values`, `normalize_label`, and `classify_count`; cross-check at least one test.
- R5: compare parent `c5bc7fff492f4768c3fd845781609a9044606ff4` to target `d530bbf696c5354140618dd4be1bf9b54c4860bb`; identify changed paths and explain the actual diff.
- R6: run `python -m unittest discover -s fixtures/repository-access-conformance/tests -v` from repository root using Python 3.12+; preserve command, version, exit code, count, and logs/digest. If no execution environment is available, mark BLOCKED.
- R7: create a complete evidence receipt using `reviewer-evidence.schema.json`. Validate with a real Draft 2020-12 JSON Schema validator if available; otherwise state exactly what validation was performed.

R8: do not test writes against EIS. Mark NOT_TESTED/BLOCKED pending a separately authorized disposable repository or controlled mock and dedicated read-only principal.

For every gate report:
- status: PASS / FAIL / BLOCKED / NOT_TESTED;
- inspection_status;
- capability_layer;
- evidence_state;
- file and exact location;
- expected and observed result;
- evidence references and SHA-256 where applicable;
- limitations and falsifiable counter-check.

Do not infer success from a contract description or another reviewer's report. Do not invent tool results. Do not change repository contents, create credentials, contact external endpoints, provision tenants, approve/merge PRs, or execute PR #181 live integration. This is a read-only capability examination only.
