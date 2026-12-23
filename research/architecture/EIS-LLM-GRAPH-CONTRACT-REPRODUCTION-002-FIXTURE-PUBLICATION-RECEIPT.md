# EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002 — Fixture Publication Receipt

Status: FROZEN_FOR_STUDENT_EXECUTION — NOT EIS ACCEPTANCE
Date: 2026-12-23

The examiner-prepared fixture bundle is frozen for student execution. The ZIP is supplied to the examiner as a separate attachment; this receipt does not claim that the binary ZIP is stored in this repository.

- Exercise: EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002
- Fixture set: 20 synthetic JSON fixtures, F01–F20
- Bundle: EIS-LLM-GRAPH-CONTRACT-REPRODUCTION-002-fixtures-v0.1.0.zip
- ZIP SHA-256: 1f54e8d8273de8a7cfd0714785601a7d3cea85e41c4473fc05894f7a32c0b0d8
- manifest.json SHA-256: 5872e5e4ba037f77925edd81a4cfb097e8fac3507988210a767be84fa5151475
- The bundle includes CONTRACT.md, README.md, manifest.json, SHA256SUMS, and F01–F20 JSON fixtures.
- JSON parse and manifest file-hash recheck: PASS (local package verification).

The contract freezes the flat graph schema, registered component types, expected MZI topology, endpoint parsing, undirected-edge canonicalization, deterministic error ordering, F17 hierarchical identity collision rule, and additional error codes for duplicate/malformed port declarations.

Limitations:
- The fixture set is synthetic and tests an abstract graph contract only.
- The fixture set has not been executed against GPT-6 or DeepSeek implementations.
- The GPT-6 Student-001 ZIP was not available in the current runtime. Its previously reported SHA-256 remains unverified in this turn. It has not been modified, replaced, or included in this fixture bundle.
- No SiEPIC extraction, GDS equivalence, optical validation, DRC, foundry, or fabrication claim is made.

This receipt is on a separate branch based on PR #161's recorded head SHA d1ca1cb0473566d37af28d1369573ec104fdbb0a. PR #161 itself remains untouched, draft, and unmerged.
