# EIS-FAB-PDK-AND-CONDUCTOR-QUALIFICATION-001

**Version:** 0.1  
**Date:** 2026-12-18  
**Status:** Research draft; HOTL review required  
**Owner:** Earth ICT, SPC (EIS)  
**Tracking:** [Issue #138](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/138)  
**Related:** [PR #137 — component-level VLPI error certificate](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/137)

## 1. Decision

EIS should reuse a foundry-released PDK as a **qualified process-design foundation within a declared scope, revision and set of assumptions**. EIS should not re-qualify the foundry's underlying process.

But PDK compliance is not a universal guarantee that an arbitrary customer design will meet application-level performance, yield, reliability, packaging or operational requirements. The foundry must state what its PDK release validates, what silicon data supports its models, and what remains the customer's responsibility.

For VLPI, the gap may not be an unqualified SOI process. It may be that the existing process and general photonics PDK do not characterize the specific VLPI components, coupled amplitude/phase transfer functions, tuning behavior, operating envelopes, interactions and system-level tolerances EIS needs.

Where those gaps exist, EIS and the foundry should jointly qualify **VLPI-specific devices/components and models** using a qualification chip and traceable metrology. The outcome might be a PDK extension, qualified component library, application-specific design kit or approved model set—not necessarily a wholly new process PDK.

The Conductor must itself be qualified in stages: first consuming trusted prior data, then interpreting real fab-returned measurements, and finally governing a production feedback loop.

## 2. Terminology and claims discipline

- **Foundry process qualification:** internal qualification of a process platform/module and manufacturing controls for a declared scope. Evidence and scope are foundry-controlled.
- **PDK release validation:** verification of rules, models, cells, scripts, decks, supported flows and documented limitations.
- **PDK-compliant design:** a customer design passes applicable versioned checks. This alone does not guarantee functional performance or yield.
- **Component qualification:** measured device behavior is correlated to a declared model over a defined domain, with uncertainty, variation and acceptance criteria.
- **Application qualification:** the composed design meets system-level functional, performance, environmental and reliability requirements.
- **Production yield qualification:** statistically defensible evidence from production-intent lots, test coverage, process control and reliability.

Avoid saying simply “correct by construction.” Prefer:

> The design is constructed and checked against a foundry-released, versioned process-design contract. Physical performance remains conditional on the contract's characterized domain, model validity, fabrication variation, assembly, operating conditions and application acceptance tests.

A foundry's internal process qualification is not automatically the same as customer-visible silicon-correlation evidence or an application-level guarantee.

## 3. Three chip classes

### 3.1 Qualification chip

Purpose: close the gap between the existing PDK and the VLPI-specific device/model evidence EIS needs.

Candidate structures, selected with the foundry:

- Process monitors and dimensional structures for the target SOI stack and patterning.
- Waveguides, bends, crossings, splitters/MMIs and couplers.
- MZI/interferometric cells with controlled geometry and phase variations.
- Heater/electrode structures for resistance, thermal response and crosstalk.
- Optical references and test access for insertion/propagation loss, phase, extinction, crosstalk and spectral response.
- Replicates across wafer locations and, where practical, multiple wafers/lots.
- Electrical, thermal and optical co-measurement hooks.

Deliverables: test-structure/DOE specification; measurement plan and uncertainty budget; raw and derived data custody; device/model correlation report and residuals; versioned component contracts/certificates; uncharacterized domains and failure modes.

A qualification chip is a learning and characterization vehicle, not necessarily a functional application demo.

### 3.2 Demo chip

Purpose: demonstrate a representative VLPI embodiment using the best currently qualified process foundation and component evidence.

Acceptance should include a declared operation/workload; frozen layout, PDK and library revisions; measured optical/electrical behavior against predeclared tolerances; calibration repeatability over declared conditions; electronic/photonic interface behavior; failures and limitations; and a transparent energy boundary if energy claims are made.

A demo proves only the demonstrated embodiment under reported conditions. It does not establish production yield, broad PVT coverage or long-term reliability.

### 3.3 Production-yield chip

Purpose: establish that a production-intent design can be manufactured repeatedly and meet acceptance criteria with quantified yield and reliability.

Required evidence: frozen production-intent design and process revisions; statistically justified wafer/lot sampling; wafer maps and die-level results; parametric distributions and failure classifications; test coverage and measurement-system analysis; process corners and model correlation; yield by wafer/lot with confidence intervals; reliability, drift and aging; assembly/packaging/test effects; and change-control rules.

Do not set a universal numeric yield target here. Product requirements and a statistically justified sampling plan must determine it.

## 4. Three Conductor classes

The Conductor is not qualified merely because its software tests pass. Its evidence pipeline, decisions and feedback authority must be qualified separately.

### 4.1 Qualification Conductor

- Read-only access to authorized PDK metadata, model packages and metrology exports.
- Immutable source custody, hashes, versioning and provenance.
- Schema normalization without erasing native values or units.
- Separation of raw observation, corrected observation, fitted parameter and derived model.
- Binding to foundry, process revision, lot, wafer, die, site, structure, tool, recipe, calibration and timestamp.
- Calibration-record and uncertainty handling.
- Lean-checked certificate consistency, domain and epoch bindings.
- Shadow-mode decisions with human review.

Exit evidence: replayable source-to-decision lineage; fail-closed handling of missing, stale, malformed and out-of-domain evidence; independent tests; no autonomous fab write/control.

### 4.2 Demo Conductor

- Consume real, authorized fab-returned measurements for a demo chip.
- Correlate results with layout, device identity, process revision and model version.
- Detect residuals, spatial trends, drift and outliers without silently deleting them.
- Generate candidate calibration/model updates with provenance and uncertainty.
- Compare predicted and measured behavior.
- Propose bounded design or test changes.
- Preserve replayable records of proposed and accepted state transitions.

Exit evidence: demonstrated learning from real measurements, reproducible calibration updates, held-out validation and explicit human/fab approval for changes. No autonomous fab equipment control.

### 4.3 Production Conductor

Additional requirements: validated production interfaces and service levels; authentication, authorization and least privilege; schema compatibility; drift/anomaly/data-quality monitoring; immutable audit; rollback, recovery, replay and idempotency; safe handling of missing, late, conflicting or superseded measurements; cross-party change control; availability, backup and incident response; cybersecurity qualification; bounded command authority and independent fab-side interlocks.

A production Conductor may recommend or submit an authorized engineering change. It must not bypass foundry process controls. Any write-capable interface is separately qualified and explicitly authorized.

## 5. Foundry / PDK / interface survey

Status: **PUBLIC** means a cited public source supports the statement; **UNKNOWN** means direct confirmation is needed. No foundry has been contacted.

| Candidate | Public PDK/process evidence | Customer metrology/interface access | MCP status | EIS relevance |
|---|---|---|---|---|
| GlobalFoundries | PUBLIC: GF describes PDKs with rules, models, libraries, DRC/LVS, reliability checks and reference flows. Historical GF silicon-photonics announcement describes full PDK and test capabilities. | UNKNOWN: current photonics PDK revision, raw wafer/die data, API/export and customer rights. | UNKNOWN; no public fab-metrology MCP endpoint identified. | High priority for SOI-first strategy. Ask what process/device qualification and silicon correlation cover. |
| Advanced Micro Foundry | PUBLIC: photonic foundry and PDK offering should be confirmed against current customer package before design decisions. | UNKNOWN: metrology schema, cadence, API/portal, SEMI exposure and data rights. | UNKNOWN; no public fab-metrology MCP endpoint identified. | High-priority SOI candidate. Establish device library, optical test structures, measurement capabilities and joint qualification path. |
| AIM Photonics | PUBLIC: multiple PDK families; kits include design guides, DRC decks, component libraries and plug-ins/scripts. PDK access/licensing is agreement-based. | PUBLIC: GitLab PDK distribution/update mechanism. Raw metrology access remains UNKNOWN. | UNKNOWN; no public fab-metrology MCP endpoint identified. | Useful comparison. Clarify commercial rights, silicon correlation and customer measurement access. |
| KLA | Metrology/inspection/process-control supplier, not a foundry PDK provider. | UNKNOWN per installed tool and fab: enabled data products, exports, APIs and customer access. | UNKNOWN; no specific MCP endpoint verified. | Survey tool-level measurement schemas, image/measurement export and calibration provenance. |
| Onto Innovation | Metrology/process-control supplier, not a foundry PDK provider. | UNKNOWN per installed tool and fab: data rights, granularity and interfaces. | UNKNOWN; no specific MCP endpoint verified. | Same tool-level questions; product APIs do not imply fab/customer access. |

### 5.1 Interface taxonomy

| Interface | Role | EIS interpretation |
|---|---|---|
| SEMI EDA / Interface A | High-volume equipment data acquisition through standardized services and data-collection plans. | Potential read-only source where the fab exposes it to the customer. Not automatically historical metrology storage or equipment control. |
| SECS/GEM | Equipment communications, status, events, reporting and defined control/configuration interactions through fab automation. | Fab-controlled interface; EIS must not assume command rights. |
| Fab MES / historian / data lake / quality systems | Lot/wafer genealogy, process history, quality disposition and historical records. | Likely needed to join measurements to process context; access is contractual. |
| Metrology vendor API/export | Instrument-specific results, images, recipes and metadata. | Potentially rich source; depends on installed options and fab policy. |
| Customer portal / qualified report | Approved customer-facing reports and selected data. | May be the initial permitted interface; require provenance, units, uncertainty and traceability. |
| MCP adapter | Agent-facing tool discovery and structured access to approved operations. | EIS layer above authorized interfaces. Preserve source identity, permissions, schema and audit; do not imply fab control. |

**Critical nuance:** SEMI EDA is a data-acquisition path. It does not replace SECS/GEM and does not itself provide arbitrary historical data or equipment control. Actual fab deployment and customer permission must be confirmed.

## 6. What exactly does a PDK qualify?

EIS should request a written qualification-scope statement from each foundry:

1. Process platform/revision: wafer diameter, SOI stack, layer thicknesses, materials, implants, etches, metallization and thermal limits.
2. Design-rule scope: layer map, dimensions, spacing, density/fill, optical-specific rules and supported curvilinear geometry.
3. Device-library scope: supported PCells/fixed cells, parameter ranges and known limitations.
4. Model scope: compact-model equations, fitted ranges, process corners/statistical models, wavelength, polarization, temperature, power and geometry domains.
5. Silicon correlation: which models/cells were compared with fabricated measurements, sample size, residuals and revision.
6. Test scope: wafer/die optical/electrical tests, reference planes, calibration and uncertainty.
7. Reliability scope: covered qualification tests and operating limits.
8. Release/change control: PDK version, errata, known issues, compatibility, process changes and requalification policy.
9. Customer responsibility: design signoff, application validation, packaging, thermal management, calibration and product qualification.

## 7. VLPI-specific qualification gap analysis

| VLPI requirement | Possible existing PDK coverage | Qualification question |
|---|---|---|
| SOI stack and waveguide geometry | Process cross-section and design rules | Are layer thickness, etch depth, sidewall and variability data available for this process revision? |
| Straight/bend waveguide loss | Library models/test structures may exist | What wavelength, polarization, geometry and temperature domains are silicon-correlated? |
| MMI/splitter | Component library may exist | Are imbalance, excess loss, phase, bandwidth and process sensitivities characterized? |
| MZI/interferometric transfer | Generic component model may exist | Is amplitude and phase jointly characterized over geometry, heater drive, wavelength and temperature? |
| Heater/electrode | Electrical/thermal models may exist | Are resistance, power, thermal crosstalk, tuning efficiency, hysteresis and aging characterized? |
| Balanced detection/receiver | May be partly outside passive PDK | Which detector/TIA interfaces, noise and linearity limits are included? |
| Cascaded interference network | Not guaranteed by a single-component PDK | How do phase errors, loss, reflections, crosstalk and shared calibration propagate? |
| Async electronic/photonic operation | Not a conventional PDK property | What timing, buffering, calibration-epoch and physical-envelope contracts are required? |

Do not assume a PDK characterizes a VLPI transfer function merely because it contains a generic MZI or MMI cell.

## 8. Canonical metrology evidence contract

Each observation should preserve:

- Foundry, process and process revision; PDK ID/version.
- Lot, wafer, die, site, structure and device identity.
- Layout hash, mask revision and design revision.
- Measurement ID/type, measurand, value and unit.
- Uncertainty and its declared convention/coverage factor.
- Instrument ID/model/software version, recipe ID/version.
- Calibration record and reference standard.
- Timestamp/timezone, environment, wavelength, polarization, temperature and operating conditions.
- Reference plane and de-embedding/correction method.
- Raw-data reference, source system/object ID, export version, custody hash and access classification.
- Classification as raw observation, corrected observation or derived parameter.
- Model ID/version, fitting method, residuals and validity domain, when applicable.
- Operation-level bindings to configEpoch, CalibrationRecordRef, AlignmentEnvelopeRef and ErrorCertificateRef, when applicable.

Never overwrite raw observations with corrected values. Preserve failed and superseded observations with explicit dispositions and lineage.

## 9. Lean and Conductor boundary

Lean should prove structural/logical obligations about evidence use, not the physical truth of an instrument or fabricated device.

Candidate obligations:

1. Source identity and immutable custody references are present and consistent.
2. Units and dimensions match the declared measurand and certificate.
3. Calibration and process revisions are compatible with the observation.
4. Device identity and layout hash bind to the correct design.
5. Measurement validity interval and operating domain cover the requested operation.
6. configEpoch binds the operation to the correct calibration, alignment and error-certificate versions.
7. Missing, stale, superseded, malformed, out-of-domain or contradictory evidence fails closed.
8. Every model update is versioned and linked to source measurements, fitting code/version, residuals and validation data.
9. Proposed changes are not silently applied; authorization is a separate predicate and actor.
10. Every permitted transition is replayable and auditable.

Lean does not prove the instrument is physically calibrated, observations are free from systematic error, the process behaved exactly as modeled, or the fitted transfer function is physically true. These are external qualification premises supported by metrology, reference standards, measurement-system analysis, statistical sampling and review.

## 10. Staged gates

| Gate | Chip maturity | Conductor maturity | Required evidence |
|---|---|---|---|
| G0 — process foundation | Existing foundry process/released PDK | Not yet qualified | PDK scope, revision, license, rules, models, known limitations and signoff path recorded. |
| G1 — VLPI component qualification | Qualification chip | Qualification Conductor | Test structures, DOE, traceable metrology, uncertainty, model correlation, variation and versioned component certificates. |
| G2 — functional demonstration | Demo chip | Demo Conductor | Frozen design/workload, real authorized fab data, measured function, calibration replay, held-out validation and energy boundary if claimed. |
| G3 — production qualification | Production-intent chip/lots | Production Conductor | Statistical yield, process corners, reliability, production test coverage, drift monitoring, rollback, access control and approved change governance. |

Chip and Conductor gates are related but not identical. A demo chip can be measured by a qualification-grade Conductor; a production-grade Conductor does not make an unqualified chip production-ready. Each earns its own evidence.

## 11. Questions prepared for GF and AMF

These are questions only. No contact is authorized.

### PDK qualification and device coverage

1. What is the current released SOI photonics PDK revision and qualified process scope?
2. Which contents are foundry-validated: DRC, LVS, PCells, compact models, statistical/corner models, optical libraries, thermal/electrical models and reference flows?
3. Which libraries have silicon correlation? Can measurement methods, sample sizes, residuals, process corners and validity ranges be shared under NDA?
4. Are MMI, MZI, phase-shifter/heater, detector and waveguide models available, and what domains are covered?
5. What is not covered by the current PDK and would require custom device/component qualification?
6. Can EIS propose a qualification chip/test reticle with process monitors and VLPI-specific interferometric structures?
7. What is the path to convert jointly characterized structures into a supported PDK extension, approved library or application note?

### Metrology and data access

8. Which wafer-level and die-level optical/electrical/physical metrology capabilities are available?
9. Which raw data, processed measurements, wafer maps and per-die results can customers receive?
10. Are uncertainty, calibration identity, reference plane, tool/recipe identity and environmental conditions included?
11. Can data be exported in a machine-readable, versioned format with stable measurement and genealogy identifiers?
12. Are customer data exposed through portal, API, database export, SEMI EDA/Interface A, SECS/GEM-derived reports or another interface?
13. If EDA is present, can an authorized customer application receive a data-collection plan, or only selected reports?
14. Which KLA, Onto Innovation or other tools are used, and which tool-generated data products can be shared?
15. Is any supported MCP server or MCP-compatible interface available for customer metrology data? If not, is a read-only API/export adapter permitted?

### Joint qualification and commercial terms

16. Who owns test structures, derived models, process learnings and jointly developed PDK extensions?
17. What NDA, PDK license, data-use, publication, export-control and commercialization terms apply?
18. What wafer/lot sampling, NRE, MPW or dedicated-run options exist for qualification versus demo?
19. What are the process/PDK change-notification and requalification policies?
20. What customer approval/change-control steps are required before an automated system may submit a design revision or process-related request?

## 12. Source ledger

Public sources support only the statements summarized here; they do not establish EIS access to the underlying PDK or fab data.

| ID | Source | Supported use | Limitation |
|---|---|---|---|
| S-001 | [GlobalFoundries — Process Design Kits](https://gf.com/design-support/process-design-kits/) | GF describes PDKs as rules, models and libraries bridging customer designs to its technologies; mentions silicon-proven models, DRC/LVS, reliability checks and reference flows. | Marketing overview; request process-specific scope, revision and silicon-correlation evidence. |
| S-002 | [GF — silicon photonics roadmap / 300 mm qualification announcement](https://investors.gf.com/news-releases/news-release-details/globalfoundries-extends-silicon-photonics-roadmap-meet-explosive) | Historical example of GF describing a silicon-photonics platform qualification on 300 mm, full PDK and photonic test capabilities. | Historical announcement; does not establish current PDK revision/status or customer metrology access. |
| S-003 | [AIM Photonics — PDKs](https://www.aimphotonics.com/pdk) | Lists PDK families and says kits include design guides, DRC decks, component libraries and plug-ins/scripts; describes GitLab distribution and updates. | Access requires request/agreement; does not publish all qualification data. |
| S-004 | [AIM Photonics — PDK agreements](https://www.aimphotonics.com/agreements) | Documents agreement-based access and distinctions among development-use and other licensing terms. | Exact rights depend on selected library and executed agreement. |
| S-005 | [IPSR-I — Silicon Photonics roadmap](https://www.ipsr-i.org/03-technologies/siliconphotonics) | Describes foundry-specific PDKs, process variability, component performance, design rules, validated cells and compact/corner/stochastic models. | Industry roadmap synthesis, not qualification evidence for a specific foundry/PDK revision. |
| S-006 | [SEMI — Next-Generation EDA Standards](https://www.semi.org/en/next-gen-semi-eda-standards) | Describes EDA/Interface A as high-speed equipment data publication to consumers via web services. | Does not establish a particular fab's customer access or historical data rights. |
| S-007 | [SEMI — Standards and Smart Manufacturing](https://www.semi.org/en/about/SEMI_Standards) | Describes EDA standards, high-speed data collection, access and equipment data. | General overview; implementation varies by fab and tool. |
| S-008 | [SEMI — SECS/GEM introduction](https://www.semi.org/en/standards-watch-2022-Sept/intro-to-semi-communication-standards) | Describes SEMI E30 GEM as a model for equipment communications and control. | Does not imply customer command authority or unrestricted access. |
| S-009 | [SEMI — December 2026 equipment communication suites](https://www.semi.org/en/standards-watch-2026-dec/reduce-integration-complexity-with-semi-equipment-communication-and-automation-standards-suites) | Distinguishes SECS/GEM command/control from EDA high-volume data acquisition. | General standard-family comparison, not evidence of deployment at a candidate fab. |
| S-010 | [SEMI — E134 Data Collection Management](https://store-us.semi.org/products/e13400-semi-e134-specification-for-data-collection-management) | Current standard listing and abstract for EDA data acquisition requests. | Full normative standard is licensed; public abstract is not an implementation review. |
| S-011 | [GF PDK design-enablement job description](https://globalfoundries.wd1.myworkdayjobs.com/en-US/External/job/Principal-Engineer-Design-Enablement-PDK---Device-Library-developer-for-Silicon-Photonics_JR-2602160) | Illustrates PDK engineering activities: device libraries, PCells, DRC/LVS QA, process-rule interpretation, release notes and limitations. | Job description, not a contractual specification or proof of a particular PDK release's validation. |

## 13. Research actions

1. Verify current GF and AMF SOI PDK offerings and access paths from current sources; do not infer availability from historical announcements.
2. Build a VLPI requirement-to-PDK coverage matrix from actual candidate component requirements.
3. Review candidate qualification-chip structures internally before any foundry engagement.
4. Identify the minimum machine-readable measurement dataset needed to support a component error certificate.
5. Separate the metrology observation schema from the MCP tool schema. MCP tools return typed, provenance-preserving evidence references.
6. Define a read-only MCP adapter only after a documented source interface and test fixture exist. No live fab endpoint is assumed.
7. Keep Lean implementation gated on Issue #117 and the component certificate design in PR #137.
8. Define production Conductor qualification only after qualification and demo stages have real, replayable evidence.

## 14. Non-authorization

This document authorizes research and source-controlled design work only. It does not authorize foundry contact, NDA execution, PDK access requests, metrology-data requests, paid software, simulation, GPU execution, physical layout, tapeout, fabrication, measurement, fab equipment access/control, production release or autonomous process changes.

## 15. Related EIS work

- [Issue #138 — PDK and Conductor qualification lifecycle](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/138)
- [PR #137 — EIS-VLPI-ERROR-CERTIFICATE-001](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/137)
- [Issue #117 — dataflow semantics and compiler lowering](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/117)
