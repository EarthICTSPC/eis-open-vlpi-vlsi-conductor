# EIS-TIAN-PTC-G0-INDEPENDENT-REVIEW-PACKET-001

**Packet status:** prepared for independent execution; not yet independently executed  
**Snapshot:** 2026-12-28  
**Canonical starting point:** [G0 issue #189](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/189)  
**Index:** [EIS-TIAN-PTC-RECONSTRUCTION-INDEX-001](../02-architecture/EIS-TIAN-PTC-RECONSTRUCTION-INDEX-001.md)  
**Manifest:** [EIS-TIAN-PTC-RECONSTRUCTION-MANIFEST-001.yaml](../02-architecture/EIS-TIAN-PTC-RECONSTRUCTION-MANIFEST-001.yaml)

## 1. Purpose and reviewer independence

This packet gives an independent reviewer a reproducible route into the Tian PTC/KKA work. The reviewer must begin from the pinned repository and commit identifiers, not from chat summaries. The reviewer must report what was actually inspected and executed.

The packet is a review protocol, not an acceptance verdict. Do not repair, merge, close, approve, or promote any branch. Do not access restricted/foundry material, spend money, or run paid simulation.

## 2. Pinned repository snapshot

Repository: `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
Default branch: `main`  
Default-branch SHA: `42b4ecde33a69b108b6277923554624f828a9add`

The manifest contains the six in-scope branch names and exact head SHAs. Before review, confirm that each SHA still exists and inspect that SHA directly. If a branch moves, do not silently replace the pinned SHA. Record a new snapshot and require a new review receipt.

## 3. Suggested review sequence

1. Read the repository [README](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/42b4ecde33a69b108b6277923554624f828a9add/README.md), [Tian Learning Path](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/42b4ecde33a69b108b6277923554624f828a9add/docs/learning-path/tian/README.md), this index and the manifest.
2. Inspect PR #98 source freeze and trace each material equation, parameter, Table S1 row, source locator and hash back to the primary article/SI.
3. Inspect PR #78 and its base branch lineage. Re-run only documented, permitted Lean/Python commands. Separate source-faithful equations, formal proof claims, numerical test claims and physical implementation claims.
4. Inspect the PCell branch at `4081c948b4fa9d7ae99235832dc355292ddacb65`. Confirm PCell scaffold behavior and distinguish generic geometry from Tian device geometry.
5. Inspect PR #186 and #187 in dependency order. Determine why current-head CI checks failed. Do not assume the candidate tensor operation matches the paper.
6. Inspect PR #175 and PR #176. Preserve the CHANGES_REQUIRED disposition until all findings are addressed and independently re-reviewed.
7. Review the SOI reproducibility inventory PR #38. Verify it remains a desk inventory rather than a foundry or physical reproduction result.
8. Run the negative control described below and record exact output.
9. Complete the reviewer report template in Section 7.

## 4. Source-custody requirements

Primary article:
- Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025), DOI 10.1186/s43074-025-00182-7.
- DOI URL: https://doi.org/10.1186/s43074-025-00182-7

Supporting Information:
- 38-page SI is linked from the PCell source audit.
- URL: https://static-content.springer.com/esm/art%3A10.1186%2Fs43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf

The SI is not vendored in the inspected PCell branch. The current manifest has no verified article/SI SHA-256 and no confirmed SI redistribution permission. Do not redistribute it unless license/permission is verified. If the reviewer cannot lawfully obtain/read the source bytes, mark source-dependent checks BLOCKED. Hashes must be computed from the actual identified bytes; do not copy a hash from a notebook record and label it a source hash.

## 5. Reproduction and evidence checks

### PCell scaffold (pinned SHA)

The PCell README records:
```bash
python -m pip install "gdsfactory==9.45.0" "PyYAML>=6,<7"
python experiments/EIS-TIAN-PTC-PCELL-001/test_topology.py
python experiments/EIS-TIAN-PTC-PCELL-001/test_pcell.py
```

Use Python 3.12 as configured in `.github/workflows/eis-tian-ptc-pcell.yml`. Record the actual installed dependency resolution. A successful test establishes only the tested generic scaffold, topology metadata checks and GDS round-trip behavior. It does not establish Tian MMI dimensions, route geometry, heater layout, port map, PDK compatibility, DRC/LVS, or fabrication readiness.

### PTC reconstruction (PR #78)

Inspect the Lean toolchain and Lake dependencies at the pinned head. The recorded checks include topology conformance PASS and two Lean-build FAIL results. Retrieve exact logs/annotations before diagnosing the failure. Do not claim formal proof success from the topology check.

### KKA attention/tensor (PR #186/#187)

The current pinned heads have failed Lean-related checks. Inspect logs and identify whether failures are inherited from base branches or introduced by the candidate modules. Confirm whether each new module is directly typechecked and whether it is imported into the normative root. A candidate shape-compatible expression is not a source-verified tensor contract.

### Source freeze (PR #98)

Inspect all six files claimed by the PR and the frozen notebook reference. Verify source transcription against primary source page/equation/table images. Table S1 values are described as fitted values, not raw measured traces. Preserve the unknown units, row-to-group mapping caveat and SI-3 variance/standard-deviation ambiguity unless the source resolves them.

### PR #175 / #176

PR #176 records CHANGES_REQUIRED. Check each finding against the exact PR #175 head. Do not use 11 optical streams as 11 independent E/O channels, a full-flow intermediate conversion count of zero, or 10 logical outputs as 10 physical receivers without additional evidence. The CLI flag `--executed-in-ci` is not itself authenticated CI provenance.

## 6. Negative control

The reviewer must create a disposable copy of the manifest (do not commit it) and deliberately corrupt one required SHA, for example replace the PCell `head_sha` with a non-hex string. Run the manifest validator implemented or selected by the reviewer. The validator must reject the malformed manifest and return non-zero. If no validator exists yet, record **BLOCKED — validator not implemented**; do not claim a pass by visual inspection.

A second useful negative control is to replace a required source hash with null while falsely setting its custody state to verified. The schema/validator should reject that contradiction.

## 7. Reviewer report template

Copy and complete this section in a separate report.

### Identity
- Reviewer name/handle:
- Reviewer organization/tool/model:
- Date/time and timezone:
- Repository:
- Default branch SHA actually inspected:
- Manifest SHA-256:
- In-scope branch SHAs actually inspected:

### Environment
- OS/runtime:
- Git version:
- Python version:
- Lean version:
- Mathlib/Lake dependency revision:
- Other relevant tool versions:

### Execution ledger

| Item | Exact command | Commit SHA | Result | Artifact/log SHA-256 | What it proves | What it does not prove |
|---|---|---|---|---|---|---|
| Source freeze audit | | | | | | |
| PTC Lean checks | | | | | | |
| PTC topology/Python | | | | | | |
| PCell topology | | | | | | |
| PCell GDS round-trip | | | | | | |
| KKA attention Lean | | | | | | |
| KKA tensor Lean | | | | | | |
| Negative control | | | | | | |

### Source transcription
- Article/SI bytes lawfully obtained?:
- Source hashes and hash command:
- Table S1 row-by-row disposition:
- Equation/figure locators checked:
- Unresolved units, normalization and mapping issues:

### Formal and software audit
- `sorry` scan:
- `axiom` / admitted-assumption scan:
- Imported modules and exact toolchain:
- Test discovery vs direct script execution:
- CI result tied to exact SHA?:
- Negative-control result:

### Findings
For each finding include: ID, artifact path, pinned SHA, line/equation locator, evidence class, observation, consequence, proposed resolution, and whether it blocks G0.

### Final disposition
- G0: PASS / PARTIAL / BLOCKED
- Scope not inspected:
- Claims not reproduced:
- Remaining blockers:
- Human decisions required:
- Reviewer signature/identity:

## 8. Evidence vocabulary

Use precise labels: SOURCE_REPORTED, TRANSCRIBED, DERIVED, ASSUMED, FORMALLY_PROVED, EXECUTED, SIMULATED, MEASURED, UNKNOWN. A single artifact may carry multiple labels for different claims. State assumptions and proof premises explicitly.

## 9. Current packet status

**NOT YET EXECUTED BY AN INDEPENDENT REVIEWER.** No independent-review pass or G0 pass is claimed by creating this packet.
