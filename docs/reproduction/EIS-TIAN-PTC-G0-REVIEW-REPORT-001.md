# EIS-TIAN-PTC-G0-REVIEW-REPORT-001 — independent review receipt

**Reviewer:** Independent LLM reviewer (DeepSeek-class model)  
**Reviewer access:** GitHub API and raw file retrieval  
**Review date:** 2026-12-29 (UTC session)  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Default-branch SHA:** `42b4ecde33a69b108b6277923554624f828a9add`  
**PR #190 head inspected:** `45b42805223e8854f23f4add8ee4db08c7ddf0b2`  
**Manifest Git blob SHA:** `61a249cbac7947ffce9f92958bf4e6fd66c8eb7a`  
**Manifest SHA-256:** Not computed.

## Scope and execution limitations

The reviewer inspected all six manifest-pinned branch SHAs and PR #190 head. The reviewer did not run Lean or Python, did not compute SHA-256 digests, and could not retrieve Actions job logs (the job-log API returned an error). The results below distinguish source inspection and GitHub check-run metadata from execution.

## Results

| Gate/item | Result | Exact SHA | Evidence and notes |
|---|---|---|---|
| Branch inventory | PASS | Six pinned SHAs | GitHub commit API and source inspection; all six SHAs exist and match manifest. Main and PR #190 head exist. |
| Source custody | BLOCKED | n/a | Article/SI SHA-256 null; local bytes false; SI redistribution not verified. SI not vendored. |
| Table S1 transcription | BLOCKED | `75a5a0a9650e6ebb2699af08db15728ee97e2866` | Units unspecified, row-to-A/B mapping non-binding, SI-3 0.0295 variance/SD unresolved; SI bytes unavailable for comparison. |
| SI equations | BLOCKED for source match | `c691a0ac…` | `EISKKA/PTCPrototype.lean` contains SI-1 S2–S4 transcription, but symbols cannot be checked against the 38-page SI because it is not vendored. |
| PTC Lean | FAIL | `c691a0ac6a380a8144bbb35412a7bb07106e2b2e` | Two `lean-build` checks failed (runs 42834210212, 42834226094). Reviewer source-inspection inference: `mziFieldPhase` is a plain `def` using noncomputable `Real.pi`; likely needs `noncomputable def`. Not independently compiled. |
| PTC topology/Python | PASS | `c691a0ac…` | Check-run metadata: topology-conformance run 42834226107 succeeded. Does not validate Lean proofs. |
| PCell scaffold | PASS — generic scaffold only | `4081c948b4fa9d7ae99235832dc355292ddacb65` | PCell GDS round-trip run 48369610881 succeeded. Not Tian geometry, PDK or physical validation. |
| KKA attention | FAIL | `707d6585253f5c150fdb0bd8b91d9ae09d9b5c61` | Two Lean checks failed. Reviewer source-inspection inference: inherited `PhysLeanBridge.lean` imports two paths absent from pinned Physlib tree; `phaseShiftMatrix2` also uses `cexp` without `noncomputable`. Candidate `AttentionContract.lean` appears type-plausible but was not compiled. |
| KKA tensor | FAIL | `935adf8a74838acde5c3b568480d9d7e4b86f780` | `tensor-contract` and `lean-build` checks failed. Exact failure not established because job logs were unavailable. |
| PR #175/#176 | CHANGES_REQUIRED persists | PR #175 head `691e5d2a68e6f398c280b7be00682cd30b18a3ec` | No corrective commit found after review. Channel count and CI provenance findings remain unresolved. |
| Negative control | BLOCKED | PR #190 head | No manifest validator/schema found at reviewed head. |
| Manifest validation | BLOCKED | PR #190 head | No schema/validator found at reviewed head; manifest declares validation not run. |

## Findings

### F1 — PTC Lean build

- Artifact: `EISKKA/PTCPrototype.lean`, declaration `mziFieldPhase`.
- Observation: plain `def` uses `Real.pi`.
- Reviewer inference: declaration may need `noncomputable def`.
- Required resolution: correct declaration or otherwise resolve computability; rebuild and record exact SHA/run.
- Evidence limitation: source-inspected and check metadata only; not independently compiled.

### F2 — KKA attention inherited build blockers

- Artifact: `EISKKA/PhysLeanBridge.lean`.
- Reviewer reports missing imported module paths in pinned Physlib dependency and a noncomputable `cexp` use.
- Required resolution: verify dependency pin, repair bridge, or isolate the candidate from the normative root and typecheck it independently.
- Evidence limitation: source-inspection inference plus check metadata; no build logs.

### F3 — KKA tensor failure undiagnosed

- Artifact: `EISKKA/TensorContract.lean` and `eis-kka-tensor-contract.yml`.
- Required resolution: retrieve exact failing step/diagnostics and rerun on same SHA.
- Evidence limitation: check metadata; source inspection inconclusive.

### F4 — Missing manifest validator

- Artifact: PR #190 manifest.
- Required resolution: add schema/validator, reject malformed SHA negative control with non-zero exit, and record execution evidence.

### F5 — Source custody

- Article/SI SHA-256 null and local bytes not retained in inspected tree; SI redistribution not verified.
- Required resolution: obtain and hash source bytes only where lawful, or preserve source-dependent checks as BLOCKED.

### F6 — PR #175/#176 corrections

- PR #176 CHANGES_REQUIRED findings remain.
- Required resolution: revise PR #175 and request re-review, or preserve unresolved state. Do not use disputed channel counts in energy equations.

## Final disposition

**G0: PARTIAL.** It cannot close on this evidence.

Uninspected scope: Actions job logs; article/SI bytes; some PR #98, #78, #186 and #187 content.  
Unreproduced claims: PTC Lean pass; KKA attention pass; KKA tensor pass; manifest schema validation; negative control; SI equation/Table S1 verification.  
Human decisions: whether to close G0 with source-dependent checks BLOCKED; whether to authorize a Physlib pin change; whether to add a validator before further review.

## Reviewer statement

The reviewer did not modify the repository, provision services, create credentials, or execute live tests. PASS/FAIL entries for Lean and PCell are based on GitHub check-run metadata plus source inspection, not independent execution. PTC and KKA-attention root causes are source-inferred; tensor failure remains undiagnosed because logs were not retrieved.

**Assign. Execute. Notify. Verify. Preserve.**
