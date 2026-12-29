# EIS-TIAN-PTC-RECONSTRUCTION-INDEX-001

**Status:** G0 discovery snapshot — PARTIAL  
**Last checked:** 2026-12-28  
**Repository:** [EarthICTSPC/eis-open-vlpi-vlsi-conductor](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor)  
**Default branch:** `main`  
**Default-branch commit:** `42b4ecde33a69b108b6277923554624f828a9add`

This index is a discovery and evidence-navigation aid. It does not endorse, accept, certify, or promote the work it lists. Each branch remains independently reviewable; human acceptance remains required.

## Start here

1. Read the [Tian Learning Path](../learning-path/tian/README.md).
2. Read the [G0 repository-readiness issue #189](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/189).
3. Use the [machine-readable branch manifest](EIS-TIAN-PTC-RECONSTRUCTION-MANIFEST-001.yaml).
4. Follow the [independent review packet](../reproduction/EIS-TIAN-PTC-G0-INDEPENDENT-REVIEW-PACKET-001.md).

## Workstream index

All head SHAs below were retrieved from GitHub PR metadata or the branch commit listing on 2026-12-28. They are immutable commit identifiers. Moving branch names are included for navigation only.

| Workstream | Branch | PR | Pinned head | Evidence state / boundary |
|---|---|---:|---|---|
| Tian KKA source freeze | `eis-tian-kka-lift-001a-source-freeze` | [#98](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/98) | `75a5a0a9650e6ebb2699af08db15728ee97e2866` | Open, draft, unmerged. Source/calibration package. Table S1 units and row mapping are not source-defined; SI-3 0.0295 variance/SD interpretation remains open. No current CI check run found for this head. |
| 10×1 PTC reconstruction | `eis-ptc-10x1-reconstruction-001` | [#78](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/78) | `c691a0ac6a380a8144bbb35412a7bb07106e2b2e` | Open, draft, unmerged; stacked on `eis-kka-lean4-formal-001`, not main. Topology conformance passed; two Lean checks failed on this SHA. Functional reconstruction only, not mask-identical or physical validation. |
| PTC PCell scaffold | `feat/eis-tian-ptc-pcell-001` | No matching PR found | `4081c948b4fa9d7ae99235832dc355292ddacb65` | Branch commit listing identifies this as head. No matching PR found in bounded search. PCell GDS round-trip check passed on this exact SHA; generic scaffold only, not Tian geometry. |
| KKA attention contract | `research/eis-kka-attention-contract-001` | [#186](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/186) | `707d6585253f5c150fdb0bd8b91d9ae09d9b5c61` | Open, draft, unmerged; stacked on `eis-kka-physlean-formal-001`. Both observed Lean checks failed on this SHA. Candidate only; exact source tensor semantics open. |
| KKA tensor operator | `research/eis-kka-tensor-operator-contract-001` | [#187](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/187) | `935adf8a74838acde5c3b568480d9d7e4b86f780` | Open, draft, unmerged; stacked on PR #186 head `707d6585…`. Observed tensor-contract and Lean-build checks failed on this SHA. Candidate contraction only; not source-frozen. |
| SOI reproducibility inventory | `eis-ptc-soi-001-reproducibility-inventory` | [#38](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/38) | `1848fa25cb35b3bd42f5208a3b72d3d8afb85805` | Open, draft, unmerged, base main. Desk inventory; does not establish foundry access or physical reproduction. |

### PCell branch recovery

The previously unresolved PCell branch is now identified at commit `4081c948b4fa9d7ae99235832dc355292ddacb65`. Its latest listed commit is “Remove duplicate topology validator” (2026-12-09), parent `94f1ec20055716bd3831f47f9390637ab6281024`.

Relevant files at that commit:
- [PCell README](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/4081c948b4fa9d7ae99235832dc355292ddacb65/experiments/EIS-TIAN-PTC-PCELL-001/README.md) — blob `f2653ec1753703dfabd0e6e4177e86a2ebcc3e9f`
- [Source audit](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/4081c948b4fa9d7ae99235832dc355292ddacb65/experiments/EIS-TIAN-PTC-PCELL-001/SOURCE_AUDIT.md) — blob `6755950df7d1b6d0afb2bdc9c669d28115c43ca9`
- [Logical topology](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/4081c948b4fa9d7ae99235832dc355292ddacb65/experiments/EIS-TIAN-PTC-PCELL-001/logical_topology.yaml) — blob `75e8e511501b6dfa054b218b38423e3ff3675215`
- [Parameters](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/4081c948b4fa9d7ae99235832dc355292ddacb65/experiments/EIS-TIAN-PTC-PCELL-001/parameters.yaml) — blob `d4b1a68a8fd55659c8f437219cec6ec50538fbd5`
- [PCell workflow](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/4081c948b4fa9d7ae99235832dc355292ddacb65/.github/workflows/eis-tian-ptc-pcell.yml) — blob `79e40970d9840da091ee0a7b4b7b74129ae4ba69`

The PCell README calls this an experimental reference scaffold. It reports a GDS round-trip check and a logical topology check; the exact latest branch SHA has one successful `pcell-gds-roundtrip` check (run [#48369610881](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/48369610881)). This is evidence for the tested scaffold pipeline only. The source audit itself is an EIS-authored record, not an independent re-audit by this index.

## Cross-branch dependencies and current blockers

- PR #78 is not based on main. Its base is `eis-kka-lean4-formal-001` at `86011c5798431e4c7693dc39924ce03ae674aed5`. Its two Lean checks failed; topology conformance passed. The complete failure diagnostics were not inspected in this G0 snapshot.
- PR #186 is based on `eis-kka-physlean-formal-001` at `34878217cab7e7c4404c7af1f8874d059f68e8c0`. Its two observed Lean checks failed on the current head.
- PR #187 is stacked on PR #186's head `707d6585253f5c150fdb0bd8b91d9ae09d9b5c61`. Its `tensor-contract` and `lean-build` checks failed on the current head; a third check was also present in the check-run response and must be examined in the full workflow review.
- PR #98 is based on main at the indexed main SHA. Its source/calibration records must be inspected directly before source-custody claims are accepted.
- PR #175 remains open/draft/unmerged at `691e5d2a68e6f398c280b7be00682cd30b18a3ec`. PR #176's independent review disposition is **CHANGES_REQUIRED**. Specifically, the 11 optical streams are not established as 11 independent E/O channels; full-flow intermediate O/E-to-E/O count remains unknown; ten logical outputs do not prove physical receiver multiplicity; the boundary labels and `io_symmetry_checked` claim need correction; and `--executed-in-ci` is caller asserted, not authenticated CI provenance. Keep these counts out of energy equations pending revision and re-review.

## Source custody snapshot

Primary article: Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025), DOI [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7).

Supporting Information (SI): [Springer Nature SI PDF](https://static-content.springer.com/esm/art%3A10.1186%2Fs43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf).

The PCell source audit states that the article and 38-page SI were reviewed. The SI itself is linked, not vendored in the inspected PCell branch. The source audit does not supply a verified SI SHA-256 or a licensing/redistribution determination. PR #98 describes a frozen notebook SHA-256 `a9c5db4b31405e2e0d3e78d9e75b79e9a1d08b36a5342fb7e42c3b59661d39f5`, but that is a notebook artifact hash, not a hash of the article or SI.

**Custody disposition: PARTIAL.** Source identity and URL are known; SI bytes/hash and redistribution permission are not established by this snapshot. Do not vendor the SI until permission is checked. Do not treat a source hash recorded elsewhere as proof of local custody or correct transcription.

## Evidence vocabulary

Use these labels distinctly:
- `SOURCE_REPORTED`: directly stated by the cited source.
- `TRANSCRIBED`: copied into EIS artifacts with source locator, not independently confirmed.
- `DERIVED`: calculated from identified inputs and stated method.
- `ASSUMED`: an explicit modeling or scaffold assumption.
- `FORMALLY_PROVED`: kernel-checked proposition with assumptions and toolchain recorded.
- `EXECUTED`: command/test actually ran on a pinned revision.
- `SIMULATED`: identified simulation run with input and solver provenance.
- `MEASURED`: physical measurement with artifact and procedure identified.
- `UNKNOWN`: required information is absent or not verified.

Do not collapse source-reported, formally proved, executed, simulated and measured into a generic “verified” label.

## G0 status and remaining work

**G0 = PARTIAL, not PASS.**

Completed in this snapshot:
- six named branches inventoried with pinned heads;
- PCell branch SHA recovered;
- PCell file-level inventory and exact-head CI result recorded;
- PR #175 independent-review blockers brought forward;
- current PR #186/#187 CI failures recorded;
- source URLs and known custody gaps recorded.

Still required:
1. Inspect PR #98 source ledger and all source/hash claims; retrieve or verify source bytes where lawful.
2. Inspect full PR #78/#98/#186/#187 diffs and workflow logs, including exact Lean diagnostics and test scope.
3. Reconcile all branch ancestry and identify any missing dependent branches/artifacts.
4. Independently verify source equation/table transcriptions, especially Table S1, without redistributing uncleared SI.
5. Build and run the review packet's negative control and validate the manifest against a schema.
6. Link this index from the repository's primary README/learning entrypoint.
7. Obtain an independent review against these exact pinned SHAs and record the reviewer/tool identity and evidence.

No later gate is advanced by this index. No tensor operation, normalization convention, PDK mapping, geometry, energy saving or tape-out readiness is accepted here.
