# EIS Video Service-Chain and AI-Inference Energy Evidence Ledger

**Contract ID:** EIS-VIDEO-ICT-ENERGY-EVIDENCE-LEDGER-001  
**Version:** 0.2  
**Status:** Draft evidence inventory / 2027 Q1 focus  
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
- **Reported finding:** The study estimates that the global-average consumption basket comprising web surfing, social media, video and music streaming, and video conferencing could account for approximately 40% of the per-capita carbon budget consistent with a 1.5°C limit; it also estimates around 55% of per-capita mineral/metal carrying capacity.
- **Critical caveat:** The approximately 40% result applies to the combined digital-content basket, not video streaming alone, and is not 40% of global ICT electricity or global emissions. Keep the per-capita carrying-capacity denominator, the study's 2020-era assumptions, and its LCA boundary attached. Do not retain the earlier 40–52% video-share formulation without a separate traceable source.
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


## 11. Evidence refinement — 2027 Q1 focus (v0.2)

**Planning-period correction:** the supplied draft called itself a 2026 Q1 focus document. Since this revision is dated 16 December 2026, the next prospective quarterly focus is **2027 Q1**. The scope and research sequence below are retained, with the quarter label advanced rather than presenting a past quarter as upcoming.

### 11.1 Boundary and denominator corrections

The Nature Communications study by Istrate et al. (2024) assesses a combined digital-content consumption basket: web surfing, social media, video and music streaming, and video conferencing. Its approximately 40% result is the estimated share of the *per-capita carbon budget consistent with a 1.5°C pathway* required by the combined basket under the study's assumptions. It is not a video-only share, not a share of global ICT emissions, and not a direct estimate of global electricity consumption. The study also reports approximately 55% of per-capita mineral and metal carrying capacity. Preserve its per-capita denominator and LCA scope.  
Source: https://doi.org/10.1038/s41467-024-47621-w  
Provenance: SOURCE_REPORTED. Review state: REVIEWED_WITH_SCOPE_LIMIT.

The Nature paper's introduction discusses broader ICT-sector estimates, including global electricity and GHG ranges, but these are contextual estimates from cited literature rather than a new direct measurement of the video service chain. Do not promote the 2–3% global-electricity or 1.0–1.7 Gt CO2e figures into this ledger's quantitative baseline until their original sources, reference years, and boundaries have been extracted and reconciled.

### 11.2 Primary video-service evidence

#### SRC-007 — BBC R&D WHP 424 (September 2025)

- **Source:** Mohit Arora, *Revisiting the Energy Footprint of Broadcast and Streaming*, BBC Research & Development White Paper WHP 424.
- **URL:** https://downloads.bbc.co.uk/rd/pubs/whp/whp-pdf-files/WHP424.pdf
- **Reference year / geography:** 2024 / United Kingdom; BBC content and BBC's in-house lifecycle energy/emissions models.
- **Boundary:** preparation (excluding production), distribution, and consumption. The paper explicitly excludes production impacts.
- **Reported energy:** approximately 907 GWh (±53.3 GWh) for the UK-wide BBC video delivery and consumption model in 2024.
- **Reported stage shares:** consumption approximately 93%; distribution approximately 6%; preparation approximately 1%.
- **Hourly anchors:** BBC iPlayer streaming approximately 65.7 Wh/viewing-hour and 14.8 gCO2e/hour; traditional broadcast approximately 57 Wh/hour and 12.8 gCO2e/hour.
- **Interpretation:** Strong primary evidence that, in this specific BBC/UK boundary, viewer consumption devices dominate the service-chain energy. This does not establish the same percentages for all video platforms, countries, device mixes, or global video.
- **Method caveat:** the 2025 paper updates the model, excludes standby power for in-home devices, and uses marginal power where possible (e.g. CDN). These assumptions affect comparability with earlier studies.
- **Provenance:** SOURCE_REPORTED (modelled estimate, not a direct global meter reading).
- **Review state:** REVIEWED_FOR_SCOPE; suitable for a BBC/UK case study, not a global factor.

#### SRC-008 — Netflix ESG Report 2022, internet transmission and user-device energy

- **Source:** Netflix, *Environmental, Social and Governance Report 2022*, “Internet Transmission and User Device Energy Use.”
- **URL:** https://s22.q4cdn.com/959853165/files/doc_downloads/2023/06/29/Netflix_2022-ESG-Report-FINAL.pdf
- **Reported estimate:** approximately 55 gCO2e for one hour of video streaming; the report's use-phase estimate attributes approximately 1% to data-centre operators, 10% to internet service providers, and 89% to physical devices used by members.
- **Within-home device breakdown shown:** subscriber-premises equipment approximately 38%, TV peripherals approximately 5%, screens approximately 46%.
- **Interpretation:** Supports the hypothesis that end-user equipment can dominate a streaming-hour footprint under this model. The 38/5/46 values are components of the 89% device share, not extra shares to add on top of 89%.
- **Critical boundary caveat:** Netflix states that internet- and device-related emissions fall outside its formal corporate carbon-footprint boundary; the report includes them here as an expanded value-chain estimate. This is a company/model-specific estimate and should not be treated as a universal global constant.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_WITH_BOUNDARY_LIMIT.

#### SRC-009 — Carbon Trust / DIMPACT video-streaming methodology

- **Source:** Carbon Trust, *Carbon impact of video streaming: Methodology and approach*.
- **URL:** https://www.carbontrust.com/our-work-and-impact/guides-reports-and-tools/carbon-impact-of-video-streaming
- **Use:** Independent methodological reference for the streaming service chain and viewing-device contribution; the Carbon Trust summary reports approximately 55 gCO2e per viewing hour in Europe and identifies the viewing device as typically the largest part of the overall footprint.
- **Caveat:** Do not conflate this model's assumptions with BBC or Netflix estimates. Record geography, electricity factors, device mix, allocation and boundary from the full report before combining or comparing values.
- **Provenance:** SOURCE_REPORTED.
- **Review state:** REVIEWED_FOR_METHOD; full component extraction remains open.

### 11.3 VRT workload evidence — separate compute sub-boundary

#### SRC-010 — VRT model identity and benchmark context

- **Source:** Liang et al., *VRT: A Video Restoration Transformer*, IEEE Transactions on Image Processing 33 (2024), DOI: https://doi.org/10.1109/TIP.2024.3372454.
- **Official implementation:** https://github.com/JingyunLiang/VRT
- **Architecture evidence:** VRT includes temporal reciprocal self-attention and self-attention, alongside parallel warping and other non-attention computation. Its published tasks include video super-resolution, deblurring, denoising, frame interpolation, and space-time super-resolution.
- **One published comparison setting:** a VRT configuration is reported at 35.6 million parameters and 243 ms runtime for a 320×180 low-quality input in a comparison table. This is configuration- and hardware-dependent and is not an energy measurement.
- **Excluded/unresolved claims:** Do not carry forward the 105.7M parameters / 4.85 TFLOPs / 88.6 ms combination as a generic VRT result without an exact source, model variant, input shape, hardware, precision, and timing protocol. It is not accepted as a canonical VRT baseline in this ledger.
- **EIS interpretation:** VRT is a credible pinned workload for operation-level analysis because its architecture contains attention and temporal fusion. It is not correct to classify the whole VRT model as KKA-addressable. Warping, feed-forward, convolutional, memory, and I/O work remain in the electronic/hybrid residual unless separately demonstrated.
- **Provenance:** SOURCE_REPORTED for architecture and benchmark configuration; energy remains UNRESOLVED.
- **Review state:** REVIEWED_FOR_MODEL_ID; energy/quality profile pending the independent REDS4 execution.

### 11.4 AI inference comparator — current published anchor

#### SRC-011 — Oviedo et al., Joule (19 August 2026)

- **Source:** Felipe Oviedo et al., *Energy use of AI inference, efficiency pathways, and test-time scaling*, Joule, Volume 10, Issue 8, Article 102430.
- **DOI:** https://doi.org/10.1016/j.joule.2026.102430
- **Reported method:** bottom-up estimate using token throughput, node power, and overhead under large-scale serving assumptions.
- **Reported estimate:** frontier-scale models (>200B parameters) on H100 nodes: median approximately 0.31 Wh/query, IQR 0.16–0.60 Wh. A 15× longer test-time-scaling scenario has median approximately 3.91 Wh/query (IQR 2.15–7.05 Wh).
- **Definition:** a query is a prompt-completion event consisting of one input sequence and the generated output sequence under steady-state serving assumptions.
- **Interpretation:** a useful published comparator and an argument for recording request length, concurrency, batching, and serving conditions. It is a model-based production-calibrated estimate, not an independently metered EIS workload or a universal query constant.
- **Earlier 2025 version:** Oviedo et al.'s 2025 perspective reported 0.34 Wh/query (IQR 0.18–0.67) for a related H100/frontier-scale scenario. Keep the 2025 and 2026 versions separate; use the 2026 Joule article as the current published anchor.
- **Provenance:** SOURCE_REPORTED (modelled estimate).
- **Review state:** REVIEWED_FOR_COMPARATOR; workload-specific EIS measurement pending.

### 11.5 Text-to-video generation — a second AI comparator, not a substitute for VRT

#### SRC-012 — Delavande, Pierrard and Luccioni, NeurIPS 2025 workshop paper

- **Source:** *Video Killed the Energy Budget: Characterizing the Latency and Power Regimes of Open Text-to-Video Models*, NeurIPS 2025 Workshop: What Makes a Good Video.
- **PDF:** https://what-makes-good-video.github.io/assets/16_Video_Killed_the_Energy_Bud.pdf
- **Reported configuration:** WAN2.1-T2V-14B, 720×1280, 81 frames, 15 fps, 50 denoising steps.
- **Reported energy:** GPU 359.7 Wh, CPU 35.6 Wh, RAM 19.8 Wh; approximately 415.1 Wh combined for the measured run. The output is 81 frames at 15 fps (approximately 5.4 seconds), not an unspecified generic “five-second video.”
- **Other models:** the paper reports a very wide range across its tested open models and default settings; those results are not interchangeable because model, frame count, resolution, frame rate, denoising steps, and quality differ.
- **Operation evidence:** the paper decomposes WAN2.1-T2V-1.3B FLOPs into self-attention, cross-attention, MLP, VAE and other components. Its reference configuration shows self-attention as a major contributor, but do not assume the same percentage for every model or workload.
- **EIS interpretation:** this is a promising high-energy-per-output candidate for further study. Attention operations are candidates for KKA mapping; MLP, VAE, text encoder, memory, and system overhead remain in the accounting boundary. High energy per output does not establish large global impact without deployment volume.
- **Provenance:** SOURCE_REPORTED / MEASURED within the paper's benchmark setup.
- **Review state:** REVIEWED_FOR_BENCHMARK_CONTEXT; reproducibility and hardware/measurement details must be captured before using as an EIS baseline.

### 11.6 Photonic device anchor — distinguish demonstrated prototype from projection

#### SRC-013 — Tian et al., PhotoniX 6, 45 (2025)

- **Source:** Ye Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX 6, 45 (2025).
- **DOI:** https://doi.org/10.1186/s43074-025-00182-7
- **Reported prototype:** 7 TOPS/W at 5 GHz on the reported 10×1 optical interference unit array.
- **Reported scaling analysis:** >500 TOPS/W is a theoretical projection for an expanded 512×512 architecture, not a measurement of the prototype.
- **EIS interpretation:** source-reported reference only. Neither figure is an EIS result, nor does device TOPS/W establish system-level Wh/query or Wh/frame. E/O and O/E conversion, laser, tuning, detector/TIA, memory, control, calibration, clock, and host energy remain required accounting terms.
- **Provenance:** SOURCE_REPORTED; prototype result and theoretical projection must remain separate.
- **Review state:** REVIEWED_WITH_DEVICE_SYSTEM_BOUNDARY_LIMIT.

### 11.7 Claims held out pending source custody

The following claims from the proposed draft are not accepted as quantitative anchors in v0.2 until their exact primary source and operating conditions are captured:

- “4K transcoding one hour can consume up to ~1 kWh”: no exact primary source and system boundary accepted yet.
- “0.099–1.085 Wh per segment across cloud instance types”: currently traceable to an illustrative patent example, not accepted as independently measured operational data.
- “35–50% of playback energy is decoding”: the cited secondary material describes decoder power as 30–40% of total device power under specific assumptions; this is not the same as decoding accounting for 35–50% of total playback energy.
- “105.7M parameters / 4.85 TFLOPs / 88.6 ms” as a VRT benchmark: model/configuration/source mapping unresolved.
- “Sora 2 Pro / Gen-4.5 315–534 Wh per video”: external runtime-based estimates, not provider telemetry or a directly measured, controlled benchmark. Keep separate from measured open-model results.
- “70B L20 run consumed 7.92 kWh”: no complete run manifest, query count, token mix, duration, power boundary, or source record is attached; do not calculate Wh/query from total run energy alone.
- Any generic statement that attention accounts for a fixed “high” percentage of VRT or LLM energy: requires model-specific operation-level FLOP and energy profiling.

### 11.8 Refined 2027 Q1 comparison

| Candidate | Current evidence anchor | EIS candidate boundary | What is still missing |
|---|---|---|---|
| Full video delivery and consumption | BBC UK 2024 model: ~907 GWh; 93/6/1 stage split; Netflix 2022 estimate: ~1/10/89 data-centre/ISP/device use-phase emissions split | No blanket KKA claim; display, home devices and network are not automatically photonic inference | Harmonized geography, device mix, service volumes, full life-cycle boundary |
| VRT / REDS4 restoration | Published VRT architecture and model configurations; REDS4 G1 custody tooling prepared | Attention/temporal operations only, subject to operation mapping | Pinned model/checkpoint, dataset hashes, GPU power trace, latency, PSNR/SSIM/LPIPS, energy/frame |
| Frontier LLM inference | Joule 2026 model-based estimate: 0.31 Wh/query median, IQR 0.16–0.60 | Attention candidate operations only; FFN, KV cache, memory and host residual retained | Reproducible serving workload, prefill/decode split, power telemetry and quality/SLO |
| Open text-to-video | WAN2.1-T2V-14B benchmark: ~415.1 Wh combined GPU/CPU/RAM for 81 frames at 720×1280, 15 fps, 50 steps | DiT attention candidate operations; MLP/VAE/text encoder and system overhead retained | Reproduce benchmark, pin commit/checkpoint, measure quality, map attention FLOPs and energy |
| Tian PTC reference | 7 TOPS/W prototype report; >500 TOPS/W theoretical projection | Device-level reference only | EIS-specific complete energy boundary and measured workload-level comparison |

**No numeric KKA-addressable percentage is assigned at this stage.** “Low / medium / high” labels in earlier drafts are qualitative hypotheses, not measured shares. Replace them with operation-level fractions only after the workload graph and measured energy profile are available.

### 11.9 Immediate 2027 Q1 execution sequence

1. **Source custody:** attach exact source links, versions, page/table/figure references, extracted values, and limitations for SRC-007 through SRC-013.
2. **One-hour viewing scenario:** create a BBC UK 2024 case-study row using the 65.7 Wh/hour streaming anchor; keep preparation, distribution, and consumption shares separate. Do not mix it with Netflix's 55 gCO2e/hour estimate as if both described the same geography and assumptions.
3. **Netflix reconciliation:** preserve 1% / 10% / 89% and the 38% / 5% / 46% within-home breakdown as a separate Netflix model case, not a universal video profile.
4. **REDS4/VRT:** continue the independent G1 dataset/checkpoint custody and GPU-runtime work. The inventory does not mark the benchmark as run.
5. **LLM comparator:** define one reproducible open serving workload and measure prefill and decode separately; use the Joule result only as an external comparator.
6. **Text-to-video:** decide whether to reproduce WAN2.1-T2V-14B as a second compute-intensive workload after the VRT and LLM profiles are specified. It is not a substitute for the REDS4 restoration workload.
7. **KKA mapping:** calculate operation-level candidate fractions from pinned graphs; separately account for memory/data movement and all E/O/O/E and control overhead.
8. **Priority assessment:** only after source custody and workload measurements, compare absolute impact and EIS product opportunity as separate scores.

**Revised bottom line:** the available primary evidence supports the proposition that, in at least two bounded video-service models (BBC UK and Netflix's reported use-phase estimate), consumption devices dominate full-chain energy or emissions. This weakens the case for treating full-chain video delivery as a direct KKA target. It strengthens the case for treating video restoration/enhancement and text-to-video generation as distinct compute workloads. Frontier LLM inference is a necessary comparator. The EIS product priority remains unresolved until measured workloads and complete system-energy boundaries are available.
