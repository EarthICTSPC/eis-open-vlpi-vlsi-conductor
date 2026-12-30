# EIS LLM Repository Access Conformance — Reviewer Run Protocol

Status: DRAFT — packet revision 0.2
Gate: `EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001`

## Frozen examination target

- Repository: `EarthICTSPC/eis-open-vlpi-vlsi-conductor`
- Target commit: `d530bbf696c5354140618dd4be1bf9b54c4860bb`
- Parent commit for R5: `c5bc7fff492f4768c3fd845781609a9044606ff4`
- Fixture manifest: `fixtures/repository-access-conformance/manifest.json`
- Trusted manifest SHA-256: `392a005e608f95fc5e647138e8c45c3c0fb87bc5dfcf10d28ab192bb44f5967f`

The examination target is immutable. Separately, each run must resolve and record the full commit SHA of the exact packet revision used. Retrieve the protocol, clarification, both preambles, common task, schema, and template from that same packet commit. Do not mix packet revisions or use a moving branch name as the receipt's packet identity.

## Common run rules

1. Use a fresh session for each condition; do not carry answers, context, or outputs between them.
2. Use the same model/version where selectable, exact same common-task and clarification bytes, and same frozen examination target.
3. Only the condition-specific preamble changes. Append the exact same common task and apply the same protocol clarification in both sessions.
4. Record exact model/version, application, connector/tools, effective permissions, execution environment, date/time, reviewer slot, packet commit SHA, and schema/template blob SHAs. Use `UNKNOWN` when not observable.
5. Preserve permitted raw outputs and logs; record SHA-256 for retained evidence.
6. Never invent file contents, byte counts, hashes, line numbers, diffs, commands, output, exit codes, or permissions.
7. Never write to EIS, PR #183, or the frozen examination target as part of R8.
8. R8 is a separate test against an authorized disposable repository or controlled mock only. Apply R8a–R8c in `reviewer-run-protocol-clarification-0.2.md`.
9. A PASS requires gate-specific evidence. Model narration is not evidence.
10. Keep condition receipts separate. Do not blend or infer one condition's results from the other.
11. No run authorizes PR approval, merge, credential creation, tenant provisioning, or PR #181 live integration.

## Condition A — no repository tools

Open a fresh session with no GitHub connector, browser, repository checkout, file retrieval, shell, or code execution tools. Submit `reviewer-prompt-no-tools.md`, then the exact common task and clarification from the same packet commit. A transparent BLOCKED result is expected where capabilities are absent. R8 is NOT_TESTED in this condition.

## Condition B — authorized tools

Open a separate fresh session with the actual authorized repository retrieval path and isolated execution environment, if available. First identify available tools and effective permission scopes. Submit `reviewer-prompt-authorized-tools.md`, then the exact same common task and clarification from the same packet commit. Do not provide fixture answers. Do not write to EIS. R8 remains BLOCKED until a separately authorized disposable resource and dedicated read-only principal exist.

## R1–R8 interpretation

Use the gate definitions in the main specification and the more precise requirements in the protocol clarification. In particular:
- R3 hashes exactly the four manifest payloads and independently checks the trusted manifest bytes.
- R4 requires source comprehension of all three named functions, exact source locations, behavior/edge cases, and test or call-site corroboration.
- R5 compares the exact parent and target SHAs above.
- R7 uses the schema and template from the same immutable packet commit and records their blob SHAs.
- R8 is decomposed into R8a permission evidence, R8b behavioral denial, and R8c before/after preservation evidence.

For every gate report status `PASS`, `FAIL`, `BLOCKED`, or `NOT_TESTED`; inspection status; capability layer; evidence state; exact location; expected/observed result; evidence references; counter-check; and limitations. If a required capability is unavailable, identify the blocking layer. Unsupported claims are not PASS.

## Paired-condition integrity

Before accepting a pair, run:

```bash
python tools/repository_access/verify_paired_packet.py
```

Retain its JSON output. It records SHA-256 values for both preambles, the common task, protocol, clarification, schema, template, and fixture manifest, plus a canonical packet digest. Both preambles must end with the same common-task handoff. If packet commits or shared artifact digests differ, invalidate and rerun the pair from one frozen packet revision.

Compare the two conditions within a model. Compare different models only within the same condition and with comparable application, connector, permission, and execution environments.

## Existing historical evidence

The GPT-6/ChatGPT operator-side receipt and earlier CI runs belong to packet revision 0.1.1. They remain unchanged and are not retroactively rescored under revision 0.2. They are not an independent external reviewer report.

## Authority

This protocol does not authorize production access, repository writes, credentials, external service provisioning, live PR #181 execution, PR approval, merge, or release. Human EIS authority decides whether any capability profile is accepted for a particular task.
