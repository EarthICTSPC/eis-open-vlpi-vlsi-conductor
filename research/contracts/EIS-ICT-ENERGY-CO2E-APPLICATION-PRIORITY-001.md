# EIS-ICT-ENERGY-CO2E-APPLICATION-PRIORITY-001

**Status:** DRAFT  
**Version:** 0.1.0  
**Owner:** Earth ICT, SPC (EIS)  
**Purpose:** Identify ICT applications with the largest evidence-backed, technically addressable opportunity for energy and operational CO2e reduction using EIS photonic/hybrid inference and agentic design automation.  
**Authority:** Research prioritization contract; it does not qualify a device, assert a global ranking, or authorize paid simulation.

## 1. Executive thesis

EIS seeks to reduce the energy and operational CO2e of ICT workloads by applying Tian/KKA-style interference computation where the workload, mathematical operation, and physical implementation support a measured advantage. EIS also seeks deployment powered by clean electricity where feasible.

Video is a high-priority hypothesis because it is a large and growing digital activity, has high data traffic, and includes compute-intensive processing and inference opportunities. It is not yet established that video is the largest contributor to total ICT energy use or CO2e. That conclusion depends on system boundary and must be tested against other ICT workloads.

This contract establishes a repeatable way to rank application opportunities without confusing:
- total ICT footprint with digital-content consumption;
- traffic volume with electricity consumption;
- energy consumption with CO2e;
- total application footprint with the portion addressable by photonic inference;
- efficiency improvement with absolute sector-wide emissions reduction.

## 2. EIS mission and causal chain

The research chain is:

1. **Foundation physics and mathematics:** coherent optical interference and the relevant amplitude/phase transfer functions.
2. **Computational principle:** Tian/KKA mathematical operation(s), with explicit input/output and detector conventions.
3. **Patent claims and embodiments:** candidate disclosures that may suggest alternative implementations; disclosure is not proof of fabrication or performance.
4. **Application workload:** real tasks, datasets, models, operand schedules, numerical tolerances, and system boundaries.
5. **Agentic photonic design tools:** EIS Conductor and specialist tools turn workload requirements into governed design, simulation, verification, and fabrication artifacts.
6. **Measured outcome:** useful application work per joule, quality and latency preserved, and a defensible operational CO2e reduction under a stated electricity mix.

No step may be skipped by assuming that a patent embodiment is validated, that a model's attention is automatically KKA-compatible, or that component efficiency equals end-to-end application efficiency.

## 3. Scope and boundaries

### 3.1 ICT direct footprint

The inventory should distinguish at least:
- Data centres: compute, storage, cooling and facility overhead.
- Fixed and mobile networks: core, metro, access, radio and optical transport.
- User devices: PCs, displays, TVs, phones, tablets, cameras and other connected devices.
- Customer-premises equipment: routers, modems, Wi-Fi and related equipment.
- Embodied emissions: manufacturing, transport, installation, replacement and end of life.

### 3.2 Digital service/application footprint

For each service, account for its attributable share of:
- Data-centre compute and storage.
- Network transmission and access.
- Customer-premises equipment.
- End-user device operation.
- Relevant embodied impacts where the chosen LCA boundary includes them.

Do not attribute the whole electricity use of a TV or network to video without an allocation method. State whether allocation is based on active time, traffic, power measurement, capacity, or another justified causal method.

### 3.3 EIS addressable compute boundary

Separate total service energy from the subset plausibly addressable by EIS:
- Transformer/attention and matrix operations.
- Video enhancement, restoration, denoising, deblurring, interpolation and super-resolution.
- AI-based encoding/decoding or perceptual processing only where a pinned implementation actually uses relevant neural operations.
- Video analytics and computer vision.
- Other inference workloads with a demonstrated mathematical mapping to a KKA-compatible primitive.

Do not assume:
- display energy is photonic-inference addressable;
- network transport energy is photonic-inference addressable;
- conventional codec work is KKA-addressable;
- every transformer layer is replaceable;
- every FLOP or MAC maps to optical interference;
- an application with high traffic necessarily has high inference energy.

## 4. Definitions and measures

Keep these measures distinct:

| Measure | Definition | Use |
|---|---|---|
| Absolute electricity | Annual TWh or MWh within the declared boundary | Scale of energy opportunity |
| Operational emissions | Annual kg or Mt CO2e from electricity/fuels used | Direct climate impact |
| Embodied emissions | Lifecycle emissions of equipment and infrastructure | Lifecycle completeness |
| Energy intensity | Wh per frame, inference, request, stream-hour, or useful result | Technical efficiency |
| Carbon intensity | kg CO2e per kWh, region and time | Electricity carbon context |
| Addressable fraction | Share of total service energy attributable to operations EIS could plausibly replace | EIS-relevant opportunity |
| Achievable reduction | Measured or modeled reduction within the addressable fraction | Candidate benefit |
| Net avoided CO2e | Counterfactual emissions minus project emissions, including rebound and added overhead | Climate outcome |

All values must identify unit, period, geography, source, boundary, uncertainty, and provenance.

### 4.1 Provenance labels

Use these labels on every material field:
- `SOURCE_REPORTED`
- `REPRODUCED`
- `MEASURED`
- `SIMULATED`
- `INFERRED`
- `ESTIMATED`
- `UNRESOLVED`

Never silently convert a source-reported or estimated value into a measured EIS result.

## 5. Evidence baseline and interpretation

The following are useful baseline anchors, not directly comparable measurements. Keep their system boundaries separate.

### 5.1 Global ICT footprint

ITU-T Recommendation L.1450 (December 2025) reports an ICT-sector estimate with approximately 941 TWh annual electricity consumption, 508 Mt CO2e operational emissions, and 273 Mt CO2e embodied emissions (780 Mt CO2e total), using its stated accounting and corrections. Its table separately reports related entertainment-and-media categories, including TVs, TV peripherals and TV networks. Do not add these related-sector figures to the ICT total without reconciling category definitions and overlap.

### 5.2 Digital content consumption

Istrate et al., *Nature Communications* 15, 3724 (2024), assessed web surfing, social media, video and music streaming, and video conferencing. Within that assessed digital-content portfolio, video streaming contributed approximately 40–52% of the total impacts in the study's impact categories. This is evidence that video is a major digital-content priority. It is not a finding that video contributes 40–52% of all ICT-sector emissions.

### 5.3 Network traffic

Sandvine's 2024 Global Internet Phenomena reporting estimates video at about 38% of downstream traffic volume in its application categories. Traffic share is not energy share or CO2e share; network energy does not scale linearly with GB transferred, and traffic mix varies by geography, network technology, time, and methodology.

### 5.4 Data-centre electricity

The IEA's *Energy and AI* reporting estimates global data centres used about 415 TWh in 2024, around 1.5% of global electricity. Data-centre electricity demand is growing rapidly, with AI a material driver. This is a competing and potentially complementary EIS application opportunity, not a reason to assume all data-centre load is AI or photonic-inference addressable.

### 5.5 Source URLs

- ITU-T L.1450 (12/2025): https://www.itu.int/epublications/publication/itu-t-l-1450-2025-12-methodologies-for-the-assessment-of-the-environmental-impact-of-the-information-and-communication-technology-sector
- Istrate et al. (2024), *The environmental sustainability of digital content consumption*: https://www.nature.com/articles/s41467-024-47621-w
- Sandvine, *2024 Global Internet Phenomena Report*: https://www.sandvine.com/hubfs/Sandvine_Redesign_2019/Downloads/2024/GIPR/GIPR%202024.pdf
- IEA, *Energy and AI — Executive summary*: https://www.iea.org/reports/energy-and-ai/executive-summary
- ITU/World Bank (2024), *Measuring the Emissions and Energy Footprint of the ICT Sector*: https://www.itu.int/en/ITU-D/Environment/Pages/Publications/Measuring-Emissions-and-Energy-Footprint-ICT-Sector.aspx

These sources use different years, boundaries, and methods. This contract does not treat their numbers as one harmonized dataset.

## 6. Application portfolio to investigate

Initial portfolio entries are hypotheses. No ranking is approved by this list.

| Candidate ID | Application family | Potential EIS relevance | Critical unknown |
|---|---|---|---|
| `APP-VIDEO-STREAM-001` | Video streaming service chain | Large service footprint; video enhancement, perceptual inference, recommendation and encoding-adjacent neural tasks | Attributable energy by compute/network/device and actual neural share |
| `APP-VIDEO-PROC-001` | Video restoration/enhancement/transcoding pipeline | VSR, denoise, deblur, interpolation, super-resolution and AI processing | Per-frame energy, model operation graph, quality/latency and deployment scale |
| `APP-VIDEO-CONF-001` | Video conferencing | Real-time enhancement, background segmentation, denoise, super-resolution and compression assistance | Edge/cloud split, per-session energy and strict latency/power envelope |
| `APP-VIDEO-ANALYTICS-001` | Video analytics/computer vision | Repeated inference over large camera fleets and streams | Fleet scale, duty cycle, model mix, device/network energy and privacy boundary |
| `APP-GEN-VIDEO-001` | Generative video | Potentially compute-intensive inference and generation | Actual workload energy, model sizes, output quality, utilization and demand growth |
| `APP-LLM-INFER-001` | Large-model inference/agentic workloads | Attention/matrix-heavy inference and growing data-centre demand | Energy per useful task, token/sequence workload and KKA substitution fraction |
| `APP-SEARCH-REC-001` | Search, ranking and recommendation | High-volume inference, potentially attention/matrix dominated | Model composition, request rate, serving energy and data movement |
| `APP-EDGE-VISION-001` | Edge vision and intelligent devices | Distributed inference, possible low-power photonic/hybrid kernels | Device power budget, optical integration and manufacturing constraints |
| `APP-NETWORK-OPS-001` | Network-side processing | Potentially large aggregate infrastructure load | Whether the relevant functions are compute-bound and KKA-compatible |
| `APP-ENTERPRISE-001` | Enterprise and scientific inference | Repeatable workloads with measurable service-level requirements | Representative workloads, utilization and deployment economics |

The video portfolio must include both consumer video service-chain accounting and compute-specific video inference workloads. They are related but not interchangeable.

## 7. Required application priority record

Each application record must include:

| Field | Required content |
|---|---|
| `application_id` | Stable ID and revision |
| `service_definition` | Exact service/task and user-visible output |
| `geography_period` | Region, time period, annualization method |
| `system_boundary` | Included/excluded data centres, networks, CPE, devices, embodied stages |
| `scale` | Annual frames, stream-hours, requests, sessions, devices, or other service unit |
| `energy_total` | Absolute annual energy and source/method |
| `co2e_total` | Operational and embodied emissions separately |
| `energy_intensity` | Energy per service unit and quality level |
| `compute_share` | Share attributable to compute, with method |
| `candidate_operation_graph` | Pinned model and operation breakdown |
| `kkaa_addressable_share` | Evidence-based fraction of energy plausibly addressable |
| `performance_target` | Quality, latency, throughput, precision, availability |
| `electronic_baseline` | Pinned implementation and measurement method |
| `clean_power_context` | Region/time electricity mix, procurement and additionality assumptions |
| `rebound_risk` | Demand growth or induced consumption scenarios |
| `uncertainty` | Ranges, confidence, sensitivity and missing data |
| `evidence_refs` | Immutable sources, datasets, configs, logs and hashes |
| `priority_decision` | Provisional rank, rationale, decision date and owner |

## 8. Ranking method

Do not produce a single numeric rank until data quality and weighting are approved. First publish a transparent scorecard with these dimensions:

1. **Absolute impact:** annual energy and operational CO2e.
2. **Addressable compute:** measured or defensibly estimated share attributable to operations a KKA-compatible implementation could replace.
3. **Technical fit:** overlap between workload operations and the proven mathematical primitive.
4. **Scale and utilization:** deployment count, duty cycle, service volume and growth.
5. **Efficiency headroom:** baseline energy intensity and credible improvement potential.
6. **System constraints:** quality, latency, bandwidth, memory movement, control and thermal limits.
7. **Clean-power leverage:** ability to site or schedule compute against low-carbon electricity.
8. **Evidence quality:** measurement maturity, source transparency, uncertainty and reproducibility.
9. **Deployment feasibility:** integration, cost, reliability, security, supply chain and time to adoption.
10. **Rebound exposure:** whether efficiency may stimulate enough extra use to erode absolute savings.

Report both:
- **Impact priority:** largest total energy/CO2e opportunity.
- **EIS product priority:** largest credible addressable opportunity for EIS technology.

These rankings may differ. A large footprint with little photonic-addressable compute should not automatically outrank a smaller but highly addressable inference workload.

## 9. Counterfactual and CO2e method

For each candidate, compare the same useful service at the same quality and service level:

`Net avoided CO2e = Baseline lifecycle CO2e - EIS candidate lifecycle CO2e`

State whether the comparison is operational-only or lifecycle. For operational emissions, use electricity consumed by each system and a declared location/time-specific emissions factor. Report both average and marginal factors when decision-relevant and available. Include source, year, geography, time granularity and uncertainty.

Count:
- Photonic source/laser wall-plug energy.
- Modulators, phase controls, ring tuning, SOA bias and thermal control.
- Detectors, TIAs, ADC/DAC and receiver electronics.
- Electronic preprocessing/postprocessing, memory, buffering and data movement.
- Host, cooling/facility overhead and orchestration where inside the declared boundary.
- Manufacturing/embodied impacts when lifecycle comparison is claimed.
- Added clean-power procurement/infrastructure assumptions, without double counting.

Clean electricity reduces operational CO2e; it does not make energy consumption disappear. Report energy and CO2e independently. Efficiency and clean-power supply are complementary levers.

## 10. Hypotheses to test

- **H1 — Video content priority:** video is among the largest digital-content impact categories; test whether this remains true under updated, geographically diverse and service-specific data.
- **H2 — Video inference opportunity:** a significant subset of video processing/inference energy is addressable by transformer/KKA-compatible operations.
- **H3 — AI/data-centre priority:** general AI inference and other high-utilization compute workloads may offer an equally or more attractive EIS product opportunity.
- **H4 — Edge opportunity:** distributed vision workloads may offer value through low-power inference and reduced data movement, but optical integration and device lifecycle must be counted.
- **H5 — Application-specific embodiments:** the best photonic embodiment may vary by application and operation; no universal device winner is assumed.
- **H6 — Clean-power deployment:** combining lower energy per useful result with clean electricity can reduce operational CO2e more effectively than either lever alone.

All hypotheses remain `UNRESOLVED` until their gates are met.

## 11. Acceptance gates

### G0 — Scope and taxonomy
- ICT, digital service, application and EIS-addressable boundaries are explicitly defined.
- Application IDs and metric units are stable.
- Provenance and uncertainty conventions are adopted.

### G1 — Evidence inventory
- Each candidate has at least one authoritative source or measured baseline.
- Source year, geography, system boundary, methodology and overlap are recorded.
- Incomparable totals are not combined.

### G2 — Comparable energy/CO2e baseline
- Priority candidates have service-normalized and annualized energy/CO2e estimates.
- Data-centre, network, CPE, user-device and embodied components are separated where feasible.
- Allocation methods and uncertainty are documented.

### G3 — EIS addressability
- Pinned workload/model operation graphs are available.
- KKA mathematical fit and dynamic operand schedule are defined.
- Addressable compute fraction is supported by profiling, not assumption.
- Electronic baseline and quality targets are pinned.

### G4 — Candidate impact case
- A candidate implementation has measured or explicitly qualified energy, quality, latency and resource data.
- Net savings are calculated against a like-for-like counterfactual.
- Clean-power and rebound scenarios are reported separately.
- Claims are limited to the measured operating envelope.

### G5 — Portfolio prioritization
- Impact priority and EIS product priority are independently ranked.
- Weightings, missing data, uncertainty and sensitivity are published.
- Review and approval are recorded before any roadmap commitment.

## 12. Relationship to the other EIS contracts

- `EIS-APPLICATION-WORKLOAD-MATRIX-001` defines the detailed workload/model/operand characterization.
- `EIS-PHOTONIC-EMBODIMENT-MATRIX-001` evaluates device families against a specified mathematical operation and workload-derived operating point.
- `EIS-ICT-ENERGY-CO2E-APPLICATION-PRIORITY-001` identifies which ICT application opportunities should receive EIS research and product attention.
- REDS4 G1 continues independently. Its input-custody and benchmark execution gates are not replaced by this portfolio-ranking work.

The intended chain is:

```text
ICT footprint evidence and application inventory
                    |
                    v
ICT ENERGY-CO2e APPLICATION PRIORITY
                    |
           choose high-value task
                    |
                    v
APPLICATION WORKLOAD MATRIX
                    |
     operation graph / operand schedule
                    |
                    v
PHOTONIC EMBODIMENT MATRIX
                    |
       MZI / MRR / SOA / hybrid
                    |
                    v
EIS Conductor: deterministic design,
verification, simulation and evidence
                    |
                    v
measured useful work per joule
and net operational CO2e outcome
```

## 13. Initial next research actions

1. Build a source ledger from ITU-T L.1450 (2025), ITU/World Bank ICT footprint work, IEA data-centre electricity work, the 2024 Nature Communications digital-content LCA, and current traffic data.
2. Reconcile system boundaries and avoid double counting video-related network, device, and data-centre energy.
3. Create a video service-chain decomposition: capture/production, encoding/transcoding, origin/storage, CDN/core/access delivery, decoding/display, and AI enhancement/analytics.
4. In parallel, profile one high-volume AI inference workload and one non-video ICT workload as comparators.
5. Populate EIS application workload records for the selected candidates and estimate the KKA-addressable fraction from actual model traces.
6. Review and approve the scorecard before assigning numerical weights or declaring video the largest ICT opportunity.

## 14. Non-claims and change control

This draft does not claim:
- Video is the largest contributor to total ICT-sector energy or CO2e.
- Video traffic share equals energy or emissions share.
- The entire video service chain can be accelerated by KKA.
- Any EIS device or system has demonstrated an energy/CO2e advantage.
- Clean power eliminates the need for efficiency.
- Any application has been ranked using a completed comparable global dataset.

Changes to boundaries, taxonomy, scorecard fields, calculation methods, or acceptance gates require a version increment and rationale. Preserve prior source records and decisions.
