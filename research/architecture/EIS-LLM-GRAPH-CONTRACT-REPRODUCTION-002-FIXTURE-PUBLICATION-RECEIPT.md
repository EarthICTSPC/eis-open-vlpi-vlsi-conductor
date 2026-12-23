# EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002 — Fixture Publication Receipt

Status: DRAFT / EXAMINER-PREPARED / NOT FROZEN FOR ACCEPTANCE
Date: 2026-12-23

This branch records the fixture-bundle publication receipt. The complete ZIP is supplied separately to the examiner; this repository receipt does not claim that the ZIP has been uploaded here.

- Exercise: EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002
- Fixture set: 20 synthetic JSON fixtures, F01–F20
- Bundle: EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002-fixtures-v0.1.0-draft.zip
- ZIP SHA-256: 342bca8166db7f33144e000cedc843181755d2cdefd0accac8e93286adff1f52
- manifest.json SHA-256: 6eac5fbdbcbd17fbac6afff57461bf74b7df969f5030b50e973c3274afb00e74
- README.md SHA-256: daea2e544d313e2163a15ce8582022b9b00c1206e0a6f25f262ac7241f85ee0a
- Fixture file hashes and sizes are enumerated in the bundle's manifest.json and SHA256SUMS.

The bundle contains positive permutation controls and negative controls for missing/unknown components, unknown ports, duplicate identities/connections, malformed records, self-connections, topology mismatch, unknown types, ambiguous hierarchical identity, duplicate ports, invalid port declarations, and malformed identity types.

Important limitations:
- The fixture set is synthetic and tests an abstract graph contract only.
- The fixture set has not been executed against GPT-6 or DeepSeek implementations.
- The GPT-6 Student-001 ZIP was not available in the current runtime and its previously reported SHA-256 has not been reverified. It is not modified or replaced.
- The fixture set is marked DRAFT_NOT_FROZEN because F17's hierarchical identity derivation and the exact error taxonomy require examiner sign-off before student execution.
- No SiEPIC extraction, GDS equivalence, optical validation, DRC, foundry, or fabrication claim is made.

This receipt is on a separate branch based on PR #161's recorded head SHA d1ca1cb0473566d37af28d1369573ec104fdbb0a. PR #161 itself remains untouched, draft, and unmerged.
