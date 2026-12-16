# EIS-G1.1 Independent Source Verification Audit

- Contract: `EIS-G1-SOURCE-REGISTRY-001`
- Audit date: 2026-12-16
- Status: source-text audit in progress; not full G1 acceptance
- Registry: `research/evidence/EIS-G1-SOURCE-REGISTRY-001.json`

## Audit method

Each registry claim was checked against the cited original publication/report or the publisher's official summary. Exact source locators and scope qualifications are recorded in the registry at both source and claim level.

A source is marked partial where the detailed original report was not publicly accessible for review or where additional version/history review is still warranted. A source-text check does not constitute independent experimental reproduction.

Source-copy SHA-256 values are null because no source bytes were successfully downloaded and archived during this audit. Hashes must be computed from actual acquired bytes, never inferred from a URL, search result, or rendered web page. Copyright and license terms are recorded per source; no copyrighted source PDFs are committed to this repository.

## Source-by-source result

| Source | Verification | Exact locator | Key qualification |
|---|---|---|---|
| BBC WHP 424 | Verified | Printed p.3, Section 4 and Fig.1; printed p.5, Section 6 | 907 GWh is UK end-to-end video delivery/consumption in 2024, preparation excludes production. 65.7 Wh/hour is BBC iPlayer representative UK viewing. Updated model excludes in-home standby power and uses marginal power where possible. |
| Netflix ESG 2022 | Verified | Printed p.27, “Internet Transmission and User Device Energy Use”; footnotes 22 and 24 | 55 gCO2e/hour uses UK emissions factors. 1/10/89 is an emissions split, not an energy split; internet/device emissions outside Netflix's formal corporate boundary. |
| Carbon Trust/DIMPACT | Partial | Official Carbon Trust announcement, 11 June 2021, key findings | Confirms ~55 gCO2e/hour for European VOD in 2020 and viewing device as largest factor. Detailed methodology PDF is gated; full boundary/allocation not yet checked. |
| Istrate et al., Nature Communications | Verified | Article 3724, Abstract (online p.1); Results, “Carbon footprint of digital content consumption” | Abstract rounds to ~40%; Results gives 41% under the specified equality-sharing/67%-likelihood 1.5°C budget scenario. Combined digital-content basket, not video alone. No single activity reference year asserted. |
| Oviedo et al., Joule 2026 | Verified | Summary; Figs.1–2 captions and associated results | 0.31 Wh/query and 3.91 Wh/query are model estimates. Preserve 500 input tokens and output-token distributions; >200B model/H100-node scenario. |
| Delavande et al., NeurIPS 2025 Workshop | Verified | Methodology Sec.4.1–4.3, printed pp.5–6; Table 2, p.6; Table 4, p.8 | Dedicated H100 SXM + EPYC; GPU/CPU measured via CodeCarbon (NVML/pyRAPL), RAM estimated by CodeCarbon heuristic; 50 prompts × 2 warm-ups + 5 runs. Table 4 component means: GPU 359.7, CPU 35.6, RAM 19.8 Wh with separate SDs. 415.1 Wh is registry arithmetic sum, not a paper-tabulated combined total; aggregate SD not calculated. |
| Liang et al., VRT | Architecture verified; commercial-use gate open | IEEE TIP 33, abstract p.2171; Section II-B, Eq.(6), pp.2174–2175; pinned repository LICENSE | Confirms TRSA, reciprocal attention, MSA and MLP. Pinned VRT repository is CC BY-NC 4.0; EIS commercial R&D use of code/checkpoint requires rights clearance or legal review. No measured attention energy share or KKA equivalence implied. |
| Tian et al., PhotoniX PTC | Verified with boundary qualification | Results prototype paragraph; SI-6 “Power efficiency estimation”, SI PDF pp.14–15 | ~7 TOPS/W is an estimate from 450 GOPS and ~65 mW assumed source+modulator power. SI-6 explicitly neglects optical receiver and ADC power in its initial estimate. >500 TOPS/W is a separate scaled-core projection. |

## Corrections applied to registry

1. Netflix geography changed to UK emissions-factor basis for the 55 gCO2e/hour comparison.
2. Nature Communications claim now records the abstract's rounded ~40% and the Results section's 41% scenario value in its uncertainty/qualification field. Its activity reference year is null with an explicit note rather than falsely equating publication year with inventory year.
3. Joule functional units now preserve the 500-input-token and 300/5,000-median-output-token regimes.
4. WAN2.1 energy is split into three author-reported component claims. The 415.1 Wh total is explicitly marked INFERRED as the arithmetic sum of the three component means; no aggregate standard deviation is invented.
5. Tian's 7 TOPS/W method now states the SI-6 power assumptions and excluded receiver/ADC power. It is not described as complete measured system efficiency.
6. VRT's architecture claim is limited to architectural evidence and makes no runtime/energy or KKA substitution claim.

## G1.1 completion criteria still open

- [x] All eight sources have been checked against original source text or official source material.
- [x] Exact page/section/table/figure locators recorded for verified claims.
- [x] Unit, geography, year, functional unit, boundary and method qualifications corrected where required.
- [ ] Carbon Trust detailed methodology PDF reviewed; current result remains partial.
- [ ] Source-copy hashes computed from lawfully acquired original bytes where permitted.
- [ ] Resolve the publisher page's 'This article has been updated' indicator; no correction notice was located in the accessible page.
- [x] Registry validator rerun on latest head; GitHub Actions run #12 completed successfully. Structural validation only.
- [ ] REDS4 dataset archive bytes/hash and extracted-frame manifest acquired and verified separately.
- [ ] VRT code/checkpoint commercial-use permission or legal clearance obtained before EIS use; checkpoint bytes/hash remain pending.

## Disposition

This audit improves source custody but does not establish EIS measurements, KKA-addressable percentages, photonic system energy savings, or physical qualification. The Carbon Trust detailed methodology, source-byte hashes, and workload dataset/model artifacts remain open.
