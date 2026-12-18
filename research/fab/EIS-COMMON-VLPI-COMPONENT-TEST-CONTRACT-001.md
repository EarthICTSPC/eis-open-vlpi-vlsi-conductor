# EIS-COMMON-VLPI-COMPONENT-TEST-CONTRACT-001

**Version:** 0.1  
**Date:** 2026-12-18  
**Status:** Research draft; HOTL review required  
**Owner:** Earth ICT, SPC (EIS)  
**Parent:** [EIS-VLPI-PDK-COVERAGE-AND-PERFORMANCE-ENVELOPE-MATRIX-001](./EIS-VLPI-PDK-COVERAGE-AND-PERFORMANCE-ENVELOPE-MATRIX-001.md)  
**Related:** [EIS-FAB-PDK-AND-CONDUCTOR-QUALIFICATION-001](./EIS-FAB-PDK-AND-CONDUCTOR-QUALIFICATION-001.md), [Issue #138](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/issues/138)

## 1. Purpose

Define one **common, process-independent performance and evidence contract** for comparing candidate SOI interferometric components implemented in different foundries and open research processes.

The contract deliberately does **not** require the same MZI width, waveguide width, bend radius, etch, heater dimensions, electrode geometry, layer stack or PCell implementation across fabs.

The common object is the declared function and its accepted performance envelope. Each foundry-specific embodiment is free to use different legal geometry and process parameters to meet that contract.

> **Same required performance; potentially different process-specific geometry.**

The test contract is common. The layout, process constraints, device parameters, model and calibration may be fab-specific. A result is comparable only when the measurement definition, operating point, reference plane, uncertainty treatment and acceptance rule are aligned.

This is a component qualification contract, not a tapeout specification, not a foundry process qualification, and not evidence that any candidate currently meets the contract.

## 2. Governing principle: separate intent, embodiment and evidence

Three layers must remain distinct:

1. **Common design intent / component contract** — what function is required, the operating domain, performance metrics, limits and uncertainty policy.
2. **Fab-specific embodiment** — a legal implementation under one exact foundry/process/PDK/run revision, with its own geometry and control parameters.
3. **Qualification evidence** — measured observations and model-correlation evidence proving whether that particular embodiment/device/population satisfies the common contract.

For example, a 450 nm waveguide in one process and a 500 nm waveguide in another are not inherently a mismatch. If both are legal under their respective PDKs and both meet the common declared transfer, loss, stability and power requirements over the same operating domain, they may be performance-equivalent for that contract. These example widths are illustrative only, not proposed dimensions or process recommendations.

Likewise, do not assume that a common nominal phase-shifter drive or heater resistance is required. The physical control parameters may differ; the common comparison is the resulting calibrated behavior and resource cost at the declared reference planes.

## 3. Scope and candidate first component

Initial target: an SOI interferometric component suitable for later use as a primitive in the candidate KKA photonic path for workload `EIS-VIDEO-VSR4-REDS4-001`.

Candidate implementations may include:
- MZI-class interferometric structures;
- process-specific splitter/combiner or MMI implementations;
- process-specific phase-shifter/heater/electrode structures;
- monitor/reference structures needed to measure the complex transfer;
- passive and active variants where the process supports them.

The contract does not prescribe one MZI topology or assert that an MZI is the final EIS product. The component is a characterization vehicle for the amplitude–phase transfer behavior EIS needs to understand.

Out of scope for this first component contract:
- full KKA network topology or scale;
- proof of SoftMax replacement or VRT output equivalence;
- complete receiver/TIA and electronic/photonic system qualification;
- production yield, lifetime, packaging reliability or six-sigma claims;
- foundry process control or process modification.

## 4. Canonical contract identity

Every test instance must bind the following identity tuple:

`(contract_id, contract_version, design_intent_id, component_role, embodiment_id, layout_hash, foundry_id, process_id, process_revision, pdk_id, pdk_version, run_id, device_id, calibration_epoch)`

Required identity fields:

| Field | Requirement |
|---|---|
| `contract_id/version` | Immutable common test contract identifier and revision. |
| `design_intent_id/revision` | Common functional intent, independent of fab geometry. |
| `component_role` | Declared role, e.g. interferometric complex-transfer primitive. |
| `embodiment_id/revision` | Fab-specific implementation identity. |
| `layout_hash` | Hash of the actual submitted/fabricated layout artifact and relevant layer-map/manifest. |
| `foundry/process/process_revision` | Exact manufacturing origin and revision; never inferred from a PDK family name. |
| `pdk_id/version/hash` | Exact PDK release, permitted-use scope and immutable package identity where lawful. |
| `run_id` | Exact MPW/fabrication run or production lot context. |
| `device_id` | Wafer/die/site/component identifier, or explicit population-scope identifier. |
| `calibration_epoch` | Calibration/alignment/configuration record governing the observation. |
| `test_protocol_version` | Version of the common measurement protocol and analysis implementation. |

Missing identity, conflicting revisions, unbound calibration or unknown reference planes produce **INCONCLUSIVE**, not a guessed match.

## 5. Fab-specific design constraints are inputs, not common equality constraints

Each embodiment must carry a process-specific constraint package. The common contract references the package by immutable identity; it does not copy or normalize away its actual constraints.

A constraint package includes, as applicable:
- silicon layer thickness and allowed width/etch/sidewall ranges;
- waveguide cross-section families and slab/rib/strip options;
- minimum feature, spacing, density/fill and bend/curvature rules;
- MMI/splitter geometry domains and port constraints;
- heater material, thickness, width, resistance range, routing and pad rules;
- electrode/material/via/metal-stack rules;
- thermal limits, oxide/cladding assumptions and process-specific exclusions;
- PCell/model version and parameter-domain constraints;
- DRC/LVS/netlist extraction decks and their versions.

For each process, a fab-specific lowering maps the common design intent to legal parameters:

`DesignIntent + FabConstraintPackage -> FabSpecificEmbodiment`

The mapping must preserve provenance and explain every process-specific choice. It may produce different geometries and different internal control settings in different fabs.

The checker must establish:
1. the embodiment declares the correct process/PDK/run package;
2. all parameters are in that package's permitted domain;
3. applicable DRC/LVS and connectivity checks pass under the pinned decks;
4. the measured performance evidence belongs to that exact embodiment;
5. the evidence satisfies the common performance contract.

Lean may check the declared parameter/domain relations and certificate logic. DRC/LVS tools and foundry signoff remain their own qualified evidence sources; Lean must not pretend to reproduce proprietary foundry checks.

## 6. Common operating-domain declaration

Before testing, the parties must freeze a common comparison domain. Values below are **to be specified by the EIS component requirement**, not silently selected by the test operator.

| Domain axis | Required declaration |
|---|---|
| Wavelength | Center, sweep/range, resolution and wavelength reference/calibration. |
| Polarization | TE/TM or other declared state; extinction/purity and alignment tolerance. |
| Optical input | Input power range, port, coherence assumptions, spectral width and modulation condition. |
| Temperature | Set point(s), allowed range, stabilization criterion and sensor uncertainty. |
| Electrical control | Voltage/current/power range, drive waveform, limits and control resolution. |
| Frequency / bandwidth | Modulation or measurement frequency range, sweep, sampling and detector bandwidth. |
| Load / termination | Electrical load, optical termination, port loading and package state. |
| Calibration | Calibration identity, epoch, method, standards, reference planes and validity interval. |
| Environment | Ambient conditions and relevant vibration, humidity or other controlled variables. |
| Operating history | Warm-up, dwell, prior drive, hysteresis path, cycling and elapsed time since calibration. |

Cross-fab comparison must use the same **declared operating points** and the same definitions. If a process cannot reach a required point, report NOT_COVERED or OUT_OF_DOMAIN; do not silently shrink the common domain to make it pass.

A process-specific embodiment may use a different internal drive or bias to realize the same output point. Record both the applied control and resulting measured behavior.

## 7. Common measurands and performance vector

The first test contract characterizes the complex optical transfer and its operational cost. Preserve raw complex observations and derived metrics separately.

### 7.1 Primary transfer measurands

At declared input/output reference planes, characterize:

- complex transfer (H(lambda,T,P_{in},u,pol)), including magnitude and phase;
- amplitude-versus-phase trajectory and coupling;
- phase tuning range and monotonicity where required;
- insertion loss and excess loss;
- extinction / null depth where relevant;
- spectral response and usable bandwidth;
- polarization dependence;
- repeatability and hysteresis under specified control paths;
- drift over specified dwell/cycle intervals;
- crosstalk / thermal interaction with adjacent structures, where applicable.

Do not reduce the transfer surface to one “MZI width” or one nominal phase value. Retain the sampled complex data, calibration and model residuals.

### 7.2 Resource and dynamic measurands

Record, where relevant:
- electrical voltage, current and heater power versus operating point;
- optical input/output power and optical loss;
- tuning energy and settling time;
- thermal time constant and thermal crosstalk;
- modulation bandwidth and response;
- detector/readout bandwidth, noise and linearity if included in the declared component boundary;
- control resolution, quantization and repeatability.

The component boundary must say explicitly whether laser, fiber coupling, driver, heater supply, receiver and TIA are included or excluded. Excluded resources must remain visible as separate system-boundary terms; they must not disappear from later EIS energy accounting.

### 7.3 Performance vector

For a declared operating point (P), store a vector such as:

`M(P) = (H_complex, loss, phase_range, amplitude_range, bandwidth, tuning_power, settling_time, hysteresis, drift, crosstalk, uncertainty)`

Not every metric is applicable to every embodiment. Applicability and exclusions must be declared before measurements and reviewed, not removed after seeing results.

## 8. Performance equivalence across different fabs

Two embodiments are **equivalent for a named contract version and domain** only if both independently satisfy the common acceptance rules over the required comparison points, with uncertainty and population scope accounted for.

Equivalence does not mean:
- identical geometry or dimensions;
- identical process stack, etch, heater material or electrode routing;
- identical PCell names or internal parameter values;
- identical raw transfer curves at every unrequired point;
- identical model implementation.

Equivalence does mean:
- same functional input/output meaning and reference-plane convention;
- same required operating domain and declared workload-relevant points;
- each required metric meets the common limit and guard-band rule;
- the uncertainty and repeatability are sufficient to decide;
- no unreported compensation or calibration dependency violates the contract;
- each result is traceable to its own embodiment and process genealogy.

Use a metric-specific comparison rule. Examples:
- upper-bounded loss: (L le L_{max});
- lower-bounded tuning range: (R ge R_{min});
- interval-bounded phase error: (|Delta phi| le phi_{max});
- complex-transfer residual: (d(H_{meas},H_{target}) le epsilon_H), with the distance metric and normalization fixed in the contract;
- tuning power and settling time: separate upper bounds, not hidden inside an optical transfer score.

The actual limits, norms, reference planes and test points remain **TBD** until the workload-derived component requirement is approved. Do not invent numerical tolerances.

If two fabs both pass the common contract but have different internal geometries, they are equivalent for that contract. If one has lower loss but higher tuning power, the outcome depends on the predeclared multi-metric limits or Pareto policy; do not collapse the tradeoff into an unapproved scalar score.

If both nominal devices pass but a qualified population does not, the population claim fails or is restricted. Single-device equivalence does not imply process-wide equivalence.

## 9. Measurement protocol and provenance

A common contract requires a common measurement definition, not necessarily identical instruments. Different instruments may be used if their traceability, calibration, bandwidth, uncertainty and reference-plane transformations are qualified to the same measurement contract.

Each observation must include:
- raw data URI/immutable artifact identity and SHA-256 (or approved equivalent);
- instrument manufacturer/model/serial, firmware/software and configuration;
- measurement recipe/protocol and analysis-tool version/hash;
- calibration standards, calibration record ID, date/time, traceability and uncertainty;
- reference-plane definition and any de-embedding/normalization steps;
- environmental sensor identities and readings;
- operator/automation identity and execution timestamp;
- wafer/lot/die/site/device/component identity;
- PDK/process/run/layout/embodiment identities;
- applied optical/electrical conditions and operating history;
- raw result, corrected result and derived result as separate records;
- uncertainty budget, repeatability/reproducibility and invalidation flags.

Never overwrite raw observations with corrected values. Preserve the transformation chain and source hashes.

### Measurement-system gate

Before interpreting small differences as device/process variation, establish:
- calibration traceability and interval;
- resolution, bandwidth, timebase and trigger uncertainty;
- reference-plane and fixture effects;
- repeatability and reproducibility (GR&R where appropriate);
- environmental stability and sensor uncertainty;
- drift, retest, outlier and invalid-run policies.

If measurement uncertainty is too large relative to a performance limit or guard band, return **INCONCLUSIVE**. In particular, a reported picosecond-scale difference is not meaningful until the complete timing measurement uncertainty and system acceptance margin are known.

## 10. Sampling and population scope

Each certificate/result must say whether it applies to:
1. one measured device;
2. a named set of devices;
3. a sampled lot/wafer population with a declared statistical claim;
4. a qualified component family over a specified process revision and domain.

Do not promote an individual device result into a foundry/process distribution claim.

Retain nested identifiers where available: fab, process revision, run, lot, wafer, site, die, component, package, instrument, recipe, calibration epoch and time. Preserve failed and censored observations with disposition.

Population acceptance requires a separate predeclared sampling plan, stable measurement system, statistical method, confidence/coverage statement and treatment of distribution tails. This contract does not assert six-sigma capability or production yield.

## 11. Decision states

For each metric, operating point and population scope, return one of:

- **PASS:** required evidence is complete and the metric satisfies the guard-banded contract.
- **FAIL:** valid evidence demonstrates violation of a required limit.
- **INCONCLUSIVE:** missing, stale, conflicting or insufficiently precise evidence prevents a decision.
- **OUT_OF_DOMAIN:** the requested point is outside the qualified model or measured domain.
- **NOT_APPLICABLE:** a metric was declared inapplicable before test, with rationale.
- **RESTRICTED_PASS:** passes only on a narrower explicitly declared domain or population scope.

Overall component status is computed from the required metric/point states using a versioned rule. A PASS at one point must not hide a FAIL or OUT_OF_DOMAIN at another required point.

## 12. Certificate and Lean-checker boundary

The component certificate should bind:
- common contract ID/version/hash;
- design-intent ID/revision;
- fab-specific embodiment ID/revision and layout hash;
- exact foundry/process/process revision/PDK/run;
- device or population scope;
- fab-specific constraint package and checker/deck identities;
- operating domain and calibration epoch;
- metric definitions, units, reference planes, limits, norms and guard bands;
- raw/derived evidence hashes and analysis version;
- uncertainty and statistical claim;
- result state, exclusions, validity interval and supersession link.

Lean-checkable obligations include:
- identity/revision/hash bindings are internally consistent;
- units and metric dimensions are compatible;
- each requested operating point lies inside the certificate's declared domain;
- the correct fab-specific constraint package is associated with the embodiment;
- the certificate's performance decision follows the versioned metric/guard-band rules;
- calibration/configuration epochs match;
- evidence and derivation references are complete;
- stale, missing, conflicting, malformed or out-of-domain inputs fail closed;
- requalification and supersession are append-only.

Lean does **not** prove that an instrument is physically calibrated, that raw data is truthful, that a population is representative, or that an empirical error bound is physically valid. Those remain qualified empirical premises.

The formal architecture is therefore:

`CommonPerformanceContract + FabConstraintPackage + Embodiment + QualifiedEvidence -> CheckedApplicabilityCertificate`

The common contract is shared; the constraint package and embodiment are process-specific.

## 13. Open PDK reference lane

Include SiEPIC EBeam / openEBL as an open reference lane, but bind each fabrication run separately. Public sources document:
- SiEPIC EBeam PDK as an open-source silicon-photonics layout/design/verification/simulation library for KLayout, with process-specific customization possible and examples including MZI structures;
- openEBL as a 220 nm SOI program with passive-only and passive-plus-heater process variants, automated test labels and historical measurement results;
- a documented 2024-07 passive-plus-heater run using TiW heaters and Au bond pads;
- a 2026-05 openEBL run described as passive silicon, which must not be mistaken for the heater-enabled process.

References:
- SiEPIC EBeam PDK: https://github.com/SiEPIC/SiEPIC_EBeam_PDK
- openEBL process and measurement overview: https://siepic.ca/openebl/
- Example 2024-07 heater run: https://github.com/SiEPIC/openEBL-2024-07-Si-Heaters
- Example 2026-05 passive run: https://github.com/SiEPIC/openEBL-2026-05

For this comparison, record exact PDK commit/release, exact run repository/commit, passive or heater-enabled process variant, actual layer/material stack, device maturity classification and the specific measurement dataset/metadata. Do not transfer heater assumptions or measurement results between run variants. A PDK library cell being labelled mature is not the same as an EIS component certificate.

OpenEBL is a useful transparent research/measurement reference, not assumed equivalent to GF or AMF and not a substitute for their process-specific qualification.

## 14. First test matrix — fields to populate, values intentionally not fabricated

| Test ID | Common measurand | Common acceptance definition | Fab-specific implementation fields | Current state |
|---|---|---|---|---|
| CT-001 | Complex transfer surface | Contract-defined (H) sampling grid and complex-distance rule | Waveguide width/cross-section, MZI geometry, splitter/MMI, process stack | Limits/domain TBD |
| CT-002 | Amplitude/phase coupling | Contract-defined amplitude–phase envelope and residual | Geometry, phase shifter, heater/electrode material and layout | Limits/domain TBD |
| CT-003 | Insertion/excess loss | Reference-plane-normalized loss limit | Coupler, waveguide, bend and MMI implementation | Limits TBD |
| CT-004 | Tuning range and monotonicity | Required range and monotonicity rule | Heater/phase-shifter type, drive range and control mapping | Limits TBD |
| CT-005 | Tuning power and settling | Separate maximum power and settling-time limits | Heater resistance, thermal path, electrode and driver mapping | Limits TBD |
| CT-006 | Hysteresis and repeatability | Predeclared control sweep/cycle and repeatability metric | Process-specific thermal/electrical design and calibration | Limits TBD |
| CT-007 | Temperature/wavelength sensitivity | Common declared domain and drift limits | Stack, cladding, heater and geometry | Domain TBD |
| CT-008 | Device-to-device variation | Predeclared population/statistical acceptance | Run/lot/wafer/site/device genealogy | Sampling plan TBD |
| CT-009 | Model-to-measurement residual | Common residual metric and validation split | Fab-specific compact model and parameter extraction | Model evidence TBD |
| CT-010 | Calibration stability | Maximum drift/recalibration interval | Process-specific control mapping and thermal behavior | Protocol TBD |

No geometry values are prescribed in this table. Each fab-specific implementation must use its own PDK legal domain.

## 15. Execution sequence and gates

1. **HOTL freezes the common intent:** confirm component role, workload-relevant operating points and required metric set.
2. **Pin candidate process packages:** exact GF and AMF PDK versions available to EIS; exact SiEPIC EBeam PDK revision and exact openEBL run/process variant. Record rights and provenance.
3. **Create fab-specific constraint packages:** machine-readable geometry/process/model domains, DRC/LVS deck versions, heater/material variants and known exclusions.
4. **Create process-specific embodiments:** same design intent, independently legal geometry; no forced equality of MZI width or heater dimensions.
5. **Qualify measurement system:** common measurement protocol, traceable standards, uncertainty budget and reference-plane alignment.
6. **Acquire authorized evidence:** only under separate explicit authorization and applicable rights. No acquisition or measurement is authorized by this document.
7. **Evaluate component certificates:** one-device claims first; population claims only with a separate sampling plan.
8. **Compose system-level error contract:** only after qualified component certificates exist.
9. **Workload-level comparison:** test the KKA hypothesis against the pinned electronic VRT reference under the workload's predeclared quality and complete-system energy contract.

No geometry freeze, qualification-chip design, foundry contact, PDK access request, measurement request, paid tool, simulation, GPU run, tapeout, fabrication or fab write/control is authorized by this research artifact.

## 16. Open questions

- Which workload-derived operating points and metric limits should EIS freeze first?
- Which exact GF and AMF PDK releases and process revisions can lawfully be inspected?
- Which exact SiEPIC EBeam PDK commit and openEBL run variant provide the best initial open comparison?
- Which measurement setup can deliver calibrated complex transfer, loss, tuning power, thermal response and uncertainty at common reference planes?
- Which device-level observations and process genealogy can each provider lawfully disclose?
- What equivalence policy is needed where one embodiment trades loss against tuning power, bandwidth against stability, or nominal performance against population spread?

## 17. Public source ledger

- SiEPIC EBeam PDK repository: https://github.com/SiEPIC/SiEPIC_EBeam_PDK — open KLayout-oriented PDK/library, process-specific design/verification resources and MZI examples.
- SiEPIC openEBL overview: https://siepic.ca/openebl/ — process variants, 220 nm SOI, measurement workflow, historical data and maturity distinction.
- openEBL 2024-07 heater run: https://github.com/SiEPIC/openEBL-2024-07-Si-Heaters — passive silicon plus TiW heater and Au pad description.
- openEBL 2026-05 passive run: https://github.com/SiEPIC/openEBL-2026-05 — separate passive-only run example.

## 18. Non-authorization

This document is a research contract proposal only. It does not authorize foundry contact, NDA execution, PDK access requests, data acquisition, paid tools, simulation, GPU execution, layout generation for fabrication, tapeout, fabrication, measurement, fab equipment access or write/control. Any such activity requires separate explicit HOTL authorization and applicable rights clearance.
