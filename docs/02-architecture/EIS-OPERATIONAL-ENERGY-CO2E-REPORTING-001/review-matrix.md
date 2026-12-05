# EIS-OPERATIONAL-ENERGY-CO2E-REPORTING-001 — Review Matrix

**Review status:** Draft engineering review; not legal advice and not a compliance determination  
**Contract version:** 0.1.0 (review additions; not frozen)

## A. California corporate GHG inventory readiness

| Requirement / capability | Current draft coverage | Finding / next action |
|---|---|---|
| Corporate reporting entity and reporting period | Partial | Organization and period are represented. Add explicit group/consolidation boundary and reporting-entity applicability assessment before any filing workflow. |
| Scope 1 direct emissions | Added in review revision | `direct_emissions_records` supports activity-based records for stationary/mobile combustion, refrigerant leakage, process and other direct sources. Validate factor units and evidence. |
| Scope 2 purchased electricity | Partial | Electricity records and location-/market-based factors are represented. Add contractual instrument quality/retirement details and explicit dual-reporting output rules before filing. |
| Scope 3 | Not covered | Keep explicitly out of scope for this initial engineering contract; define a separate value-chain activity model if needed. |
| CARB filing and assurance | Not covered | Do not present this schema as CARB's reporting template, a legal applicability test, or an assurance-ready inventory. |

**Regulatory reference:** California SB 253 and CARB's Initial Regulation. CARB states that first-year 2026 reporting covers Scope 1 and Scope 2; Scope 3 begins in subsequent reporting years. The general statutory reporting-entity threshold is U.S.-based companies with more than $1 billion annual revenue doing business in California. Applicability and current filing instructions require entity-specific legal review.

## B. EU data-center energy reporting readiness

The EU data-center reporting model applies to data-center operators and is organized per physical data-center location. Delegated Regulation (EU) 2024/1364 applies to data centers with installed IT power demand of at least 500 kW. It specifies reporting information, KPI measurement methods, and a ten-year record-retention requirement for measurement points and devices.

| EU data element | Schema coverage | Finding / next action |
|---|---|---|
| Name, owner/operator, location, data-center type, structure, entry into operation | Added/reserved | Local Administrative Unit code and exact national reporting identifiers still require validation. |
| Installed/rated IT power; total and computer-room floor area | Added/reserved | Preserve source measurement or rated-load fallback and the chosen basis. |
| Total data-center energy; IT energy; backup generation | Energy categories plus facility fields | Define measurement points, supply boundaries, fuel/heat inputs, UPS/PDU basis, and method references. |
| Electrical and cooling redundancy | Added/reserved | Use the prescribed level descriptions; ensure values are not free-form ambiguous in a future schema revision. |
| Water input and potable water | Added/reserved | Retain measurement category/method and site boundary. |
| Waste heat reused and temperature; IT intake-air set point | Added/reserved | Distinguish heat produced from heat actually reused outside the data-center boundary. |
| Renewable energy | Partial | Need to align energy-source classification and calculation method with the applicable annex. |
| Server/storage capacity | Added/reserved | Confirm units and coverage percentages required by the reporting methodology. |
| Incoming/outgoing bandwidth and data traffic | Added/reserved | Use GB/s for bandwidth and exabytes for traffic volume; do not conflate volume with bandwidth. |
| Measurement point/device records | Partial | Schema reserves retention years and evidence references; implement durable records management and ten-year retention controls outside JSON validation. |
| PUE/WUE/ERF/REF | Derived indicators not yet implemented | Add a separate deterministic calculator with source-field mapping, units, missing-data behavior, and reproducible tests. |

## C. EIS workload engineering readiness

| Engineering question | Current draft coverage | Required discipline |
|---|---|---|
| What workload is running? | Modality, task type, model, version, hardware/software configuration | Pin workload definition, dataset, prompt/input distribution, batch, sequence length, and run configuration. |
| What counts as useful work? | Accepted count and quality predicate | Record attempted/completed/rejected/accepted counts and evaluation evidence; do not count rejected or failed outputs as useful. |
| What energy is counted? | Facility, IT, component and allocated-system categories | Declare boundary; meter or account for accelerator, host, memory, storage, network, optical source, drivers, detectors, control, calibration, idle, cooling and power delivery. |
| Is the comparison fair? | Electronic/photonic/hybrid implementation class and optional baseline ID | Require matched task, quality, precision, service constraints, and reporting period; disclose allocation and exclusions. |
| What is the operational carbon impact? | Emission factors and calculated emissions | Match factor geography and time period to electricity consumption; preserve location-based and market-based results separately. |
| How reliable is the result? | Evidence class and uncertainty fields | Preserve meter identity, calibration, sampling interval, uncertainty, repeats, variance and missing-data status. |
| Does photonics help? | Data model can represent implementations | No performance conclusion until complete-system measurements show lower energy and CO2e per accepted useful unit. |

## D. Open design decisions before v1.0.0

1. Corporate group/consolidation model and legal-entity boundary.
2. Exact Scope 1 factor units, gas-specific GWP metadata, and refrigerant mass accounting.
3. Market-based Scope 2 contractual instrument metadata and residual-mix handling.
4. EU national reporting identifiers, full Annex I/II field mapping, and KPI formulas.
5. Meter topology, time-series granularity, uncertainty propagation, and allocation controls.
6. Workload benchmark manifest and paired electronic/photonic experiment protocol.
7. Data retention, immutability, access control, review signatures, and correction/supersession process.
8. Versioned calculation engine with known-answer fixtures and independent review.

## E. Decision

The current branch is a **draft data-contract prototype** with a passing schema/fixture CI gate. It is not a complete regulatory reporting implementation, a verified GHG inventory, or evidence that a photonic system reduces total energy.

Recommended sequence: complete the field mapping; add independent deterministic calculation tests; review the paired workload methodology; then request human approval to freeze.
