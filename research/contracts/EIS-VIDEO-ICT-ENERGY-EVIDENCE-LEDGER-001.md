# EIS Video Service-Chain and AI-Inference Energy Evidence Ledger

**Contract ID:** EIS-VIDEO-ICT-ENERGY-EVIDENCE-LEDGER-001  
**Version:** 0.1  
**Status:** Research inventory / evidence collection plan  
**Parent:** EIS-ICT-ENERGY-CO2E-APPLICATION-PRIORITY-001  
**Date:** 2026-12-16  
**Repository:** EarthICTSPC/eis-open-vlpi-vlsi-conductor

## 1. Purpose

Create a traceable, boundary-aware inventory of energy and greenhouse-gas evidence for (a) video delivery and processing and (b) large-scale AI inference. The inventory is intended to support two separate decisions:

1. **Impact priority:** which ICT or adjacent digital-media activities contribute the greatest absolute electricity use and operational CO2e within a clearly stated boundary?
2. **EIS product priority:** which operations have a technically credible, measurable fraction that could be served by EIS photonic or hybrid inference?

This ledger is not a ranking and does not establish video as the largest contributor to ICT energy or emissions. It creates the evidence structure needed to test that hypothesis.

## 2. Governing rules

- Follow the system boundary and life-cycle reporting discipline in ITU-T L.1450 (2025) and L.1410 (2024).
- Record operational electricity and operational CO2e separately from embodied emissions. Do not combine them without an explicit life-cycle calculation.
- Record geography, year, functional unit, system boundary, allocation method, electricity mix/emission factor, uncertainty, and evidence quality for every quantitative claim.
- Do not infer electricity or emissions from traffic share, view count, bitrate, token count, TOPS, or model FLOPs alone.
- Do not allocate all video service-chain energy to AI inference. Encoding, storage, transport, decoding, display, and device manufacturing are separate activities.
- Do not treat all data-centre electricity as AI energy or all AI inference as KKA-addressable.
- Prevent double counting when a component is already included in a network, data-centre, end-user-device, or service-level inventory.
- Keep source-reported, measured, simulated, inferred, and unresolved values distinct.
- No weighted numerical ranking until boundaries, source quality, allocation rules, and scorecard weights are reviewed and approved.

## 3. Evidence record schema

Every source or derived estimate shall carry the following fields:

| Field | Required content |
|---|---|
| Evidence ID | Stable identifier, e.g. VID-DC-001 or AI-INF-001 |
| Source | Publisher, title, version/date, URL, DOI if available |
| Geography | Global, country, region, or deployment location |
| Reference year | Year represented by the data, not merely publication year |
| Functional unit | kWh/year, Wh/viewing-hour, Wh/inference, Wh/token, kg CO2e/year, etc. |
| Boundary | Included stages, assets, and life-cycle phases |
| Activity denominator | Viewing hours, active users, GB transported, inferences, tokens, requests, etc. |
| Energy | Reported or measured electricity; retain source units |
| Emissions | Operational CO2e and factor/source; embodied CO2e separately |
| Allocation | How shared assets and overhead are assigned |
| Method | Metering, telemetry, LCA, model, extrapolation, proxy |
| Uncertainty | Range, sensitivity, confidence, or explicit not reported |
| Provenance class | SOURCE_REPORTED / MEASURED / SIMULATED / INFERRED / UNRESOLVED |
| EIS relevance | PHOTONIC_CANDIDATE / ELECTRONIC_REQUIRED / HYBRID_CANDIDATE / UNRESOLVED |
| Limitations | Missing data, caveats, comparability restrictions |
| Review state | UNREVIEWED / REVIEWED / ACCEPTED_FOR_COMPARISON |

## 4. Video service-chain inventory

The service chain is deliberately decomposed into distinct stages. A stage may be included in a source's boundary, excluded, or only partially represented.

| Stage | Activity and assets to inventory | Key energy/emissions questions | Initial EIS relevance |
|---|---|---|---|
| V0 Capture and production | Cameras, sensors, production workstations, ingest | Are production assets included? Is their use and embodied footprint material to the chosen service boundary? | Mostly electronic; AI production tools are a separate inference workload |
| V1 Encoding and transcoding | Live and file-based codecs, CPU/GPU/ASIC encoders, packaging | Energy per encoded hour, codec, resolution, frame rate, quality target; fleet utilization and re-encoding frequency | Neural codec tools only if a pinned model and operation graph demonstrate a candidate |
| V2 Origin storage and retrieval | Object storage, origin servers, metadata, storage media | Storage capacity, replication, retention, reads, storage power, embodied assets | Mostly electronic/data movement; inference only for specific AI operations |
| V3 CDN and edge delivery | CDN caches, edge servers, cache-fill and origin traffic | Cache hit ratio, edge location, server/network power, allocation per viewing hour | Not automatically KKA-addressable |
| V4 Core and access transport | Core, metro, fixed/mobile access networks, routers, optical links, base stations | kWh by network segment and traffic/load; idle power; geography and access technology | Not automatically KKA-addressable; possible separate optical-transport work |
| V5 Customer-premises equipment | Modems, routers, set-top boxes, gateways | Device power profiles, idle/active time, installed base, ownership and allocation | Electronic; not inference unless device runs an identified model |
| V6 Decode and display | TV, monitor, phone, tablet, decoder SoC/GPU | Device energy by resolution, brightness, codec, frame rate, viewing duration | Primarily electronic; AI enhancement is a separable operation |
| V7 AI video processing | Super-resolution, denoising, deblurring, interpolation, restoration, analytics | Inference energy per frame/clip, model, quality, batch, throughput, accelerator, memory and host energy | Primary EIS photonic/hybrid candidate set, subject to operation-level proof |
| V8 Recommendation and advertising | Ranking, retrieval, personalization, ad selection and serving | Per-request inference energy, request volume, caching, model mix, data-centre overhead | Potential inference candidate; must profile actual model graph |
| V9 End-of-life and embodied assets | Manufacture, replacement, disposal of devices, network and data-centre assets | Embodied CO2e, lifetime, replacement rate, allocation convention | Not reduced directly by inference substitution; possible indirect effect only with evidence |

### 4.1 Required service-chain accounting views

Maintain at least three non-additive views:

- **Operational service-chain view:** V1–V8 energy and operational CO2e for a defined viewing/service scenario.
- **ICT-sector view:** assets allocated to ITU-T L.1450 categories (data centres, networks, end-user goods, ICT services) without adding entertainment/media categories that the standard treats separately.
- **EIS-addressable inference view:** only the measured energy attributable to identified neural inference operations within V7/V8 or other evidenced model workloads.

A single source may contribute to more than one view, but its values must not be summed across views. Mark overlap explicitly.

## 5. AI-inference comparator

The comparator is not “all data-centre energy.” It is a defined serving workload with an identifiable model, request distribution, output quality, deployment scale, and measured energy boundary.

Required comparator record:

| Dimension | Required specification |
|---|---|
| Model identity | Architecture, immutable source commit, checkpoint hash, precision/quantization |
| Serving context | Provider/deployment, accelerator, host, memory, runtime, batching and concurrency |
| Workload | Requests, input/output lengths or tensor shapes, arrival distribution, cache hit rate |
| Useful result | Task-specific quality/accuracy and service-level constraints |
| Energy boundary | Accelerator + host + memory + power/cooling overhead where measurable; disclose exclusions |
| Metrics | Wh/request, Wh/token where appropriate, throughput, latency distribution, utilization |
| Emissions | Operational CO2e using location- and time-appropriate electricity factors |
| Scale | Request volume, active hours, fleet utilization, geographic deployment |
| EIS operation mapping | Operation graph; candidate matrix/interference operations; electronic residual work |
| Evidence | Raw telemetry, measurement procedure, calibration, uncertainty, immutable artifacts |

For tokenized models, report Wh/token only alongside the exact token accounting convention (input, output, or combined) and request mix. For non-tokenized inference, use Wh/inference or a task-specific functional unit. Do not compare Wh/token directly with Wh/frame or Wh/viewing-hour without an explicit common service function and quality constraint.

## 6. Initial source ledger

The following entries are starting evidence, not a completed harmonized dataset.

### SRC-001 — ITU-T L.1450 (2025)

- **Source:** ITU-T Recommendation L.1450 (12/2025), *Methodologies for the assessment of the environmental impact of the ICT sector*.
- **URL:** https://www.itu.int/epublications/publication/itu-t-l-1450-2025-12-methodologies-for-the-assessment-of-the-environmental-impact-of-the-information-and-communication-technology-sector
- **Use:** Governing ICT-sector boundary and life-cycle methodology; recommends transparent category reporting, source quality, energy factors, and separate operational/embodied results.
- **Reported baseline example:** 941 TWh annual ICT electricity; 508 Mt CO2e operational; 273 Mt CO2e embodied; 780 Mt CO2e combined, for the example footprint and its stated methodology/year.
- **Critical caveat:** This is not a current 2026 measured total and not a video-specific estimate. The Recommendation separately reports related entertainment-and-media categories; do not add those categories to the ICT total without reconciling definitions and overlaps.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_FOR_METHOD; baseline comparability still requires checking the underlying reference year and Appendix X scope.

### SRC-002 — ITU, *Measuring what matters: How to assess AI’s environmental impact* (2025)

- **URL:** https://www.itu.int/dms_pub/itu-s/opb/gen/S-GEN-GDA.001-2025-PDF-E.pdf
- **Use:** AI inference measurement framework. Gives energy per inference as total runtime energy divided by inference count, and token-normalized metrics for tokenized models.
- **EIS use:** Adopt the measurement principle, but require full system boundary, workload mix, useful-result quality, and serving context in the record.
- **Critical caveat:** A normalized per-token value alone is not a system footprint and cannot be extrapolated globally without deployment volume, model mix, utilization, energy boundary, and geography.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_FOR_METHOD.

### SRC-003 — Carbon Trust / DIMPACT, *Carbon impact of video streaming: Methodology and approach* (2021)

- **URL:** https://ctprodstorageaccountp.blob.core.windows.net/prod-drupal-files/documents/resource/public/Carbon-impact-of-video-streaming.pdf
- **Use:** Explicit video-streaming component boundary covering data centres, transmission, and end-user devices; describes data-centre storage/encoding/CDN functions and viewing-hour functional units.
- **Reported method detail:** The conventional boundary described in the methodology uses in-use electricity and excludes embodied carbon and end-of-life emissions for data centres, network equipment, and end-user devices.
- **Critical caveat:** Its boundary is not a full life-cycle footprint. Its reported component estimates must be reviewed for year, geography, member data, and comparability before being used as current global factors.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_FOR_BOUNDARY; quantitative factors require source-page extraction and harmonization.

### SRC-004 — UNCTAD, *Digital Economy Report 2024*, Chapter III

- **URL:** https://unctad.org/system/files/official-document/der2024_ch03_en.pdf
- **Use:** Independent discussion of video streaming energy across data centres, transmission networks, and viewing devices; reviews divergent estimates and revisions.
- **Critical caveat:** Historical estimates cited in the report differ materially because of boundary and methodological assumptions. Do not select a headline number without tracing its original study and functional unit.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_FOR_CAVEATS.

### SRC-005 — ITU-T L.1410 (11/2024)

- **URL:** https://www.itu.int/rec/dologin_pub.asp?id=T-REC-L.1410-202411-I%21%21PDF-E&lang=e&type=items
- **Use:** Life-cycle assessment methodology for ICT goods, networks, and services. Supports preference for long-duration live measurements where feasible and transparent modelling when direct measurements are unavailable.
- **Critical caveat:** Measurements from a laboratory snapshot or a traffic proxy are not equivalent to long-duration real-world use profiles.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_FOR_METHOD.

### SRC-006 — Istrate et al., *The environmental sustainability of digital content consumption*, Nature Communications (2024)

- **DOI:** https://doi.org/10.1038/s41467-024-47621-w
- **Use:** LCA of a defined digital-content portfolio, including web, social media, video/music streaming, and video conferencing.
- **Reported finding:** Video streaming contributes approximately 40–52% of impacts within the study's assessed digital-content portfolio across impact categories.
- **Critical caveat:** This is not 40–52% of all ICT-sector electricity or emissions. Portfolio, geography, user/device assumptions, and impact category must remain attached to the statistic.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_WITH_SCOPE_LIMIT.

## 7. First comparison matrix — no ranking assigned

| Candidate | Absolute-impact evidence needed | EIS-addressable evidence needed | Current state |
|---|---|---|---|
| Video streaming service chain | Harmonized DC, network, CPE, end-user-device use and embodied inventory | Identify and meter AI-only processing; exclude delivery/display energy unless separately justified | UNRESOLVED |
| Video enhancement/restoration inference | Deployment volume, frames processed, energy per frame/clip, quality target | Pinned models and operation graph; measured energy and candidate substitution fraction | REDS4 G1 tooling prepared; no benchmark result |
| LLM/transformer inference | Serving fleet electricity, request/token mix, utilization, location and grid factor | Per-operation graph, dynamic operands/weights, candidate primitive mapping, electronic residual energy | UNRESOLVED |
| Recommendation/ranking inference | Request volume and fleet energy allocated to inference | Pinned model, energy/request, candidate operations and quality/latency constraints | UNRESOLVED |
| Encoding/transcoding | Fleet energy by codec/resolution/quality and asset utilization | Neural codec model evidence only; conventional codec work is not assumed photonic | UNRESOLVED |

## 8. Minimum next research tasks

1. Extract the precise reference year, geography, functional units, boundary, and uncertainty from the ITU L.1450 example tables and supporting source references.
2. Extract Carbon Trust/DIMPACT component assumptions and energy intensities by data centre, network, and end-user device; preserve its operational-only boundary.
3. Reconcile the Nature Communications digital-content portfolio result with its exact denominator and impact categories. Retain the 40–52% result only within its stated study boundary.
4. Build a normalized scenario for one viewing hour, with separate rows for data centre, network, CPE, display/device, and AI enhancement. Leave unsupported components blank rather than filling them with proxies.
5. Define one AI-inference comparator workload and its functional unit. Prefer actual telemetry from a reproducible open model deployment; do not substitute vendor-wide estimates for workload measurements.
6. For each candidate workload, map the model operation graph and classify each operation as PHOTONIC_CANDIDATE, ELECTRONIC_REQUIRED, HYBRID_CANDIDATE, or UNRESOLVED.
7. Publish source data, extraction notes, calculations, and uncertainty before assigning priority weights.

## 9. Acceptance gates

- **G0 — Contract integrity:** schema, categories, boundaries, and provenance labels are internally consistent.
- **G1 — Source custody:** each quantitative record has an accessible source, exact reference location, version/date, and extraction note.
- **G2 — Boundary harmonization:** functional units, geography, reference years, operational/embodied treatment, and overlaps are explicitly reconciled.
- **G3 — Workload characterization:** at least one video inference workload and one AI-inference comparator have pinned artifacts and reproducible operation/energy records.
- **G4 — EIS addressability:** candidate fraction is supported by operation-level mapping, with residual electronic and system overhead retained.
- **G5 — Comparative assessment:** only after G0–G4, perform a transparent comparison and propose scorecard weights for human review.

No gate is passed by literature review alone where measured workload or device evidence is required.

## 10. Explicit non-claims

This ledger does not claim that:
- video is the largest source of ICT energy or CO2e;
- video traffic share equals energy or emissions share;
- all video service-chain energy is addressable by photonic inference;
- all data-centre energy is AI inference;
- KKA replaces SoftMax or all attention operations;
- a lower accelerator energy metric necessarily lowers total system energy or CO2e;
- any EIS device or architecture has been physically qualified.

**Current conclusion:** video is a justified high-priority research candidate because it spans large-scale digital-content use and contains identifiable AI enhancement/analytics workloads. Its global impact rank and EIS-addressable fraction remain unresolved pending boundary-harmonized evidence and workload measurement.
