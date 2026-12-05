# EIS-OPERATIONAL-ENERGY-CO2E-REPORTING-001

**Status:** Draft v0.1.0 — proposed contract; not frozen  
**Owner:** Earth ICT, SPC (EIS)  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Branch:** `eis-operational-energy-co2e-reporting-001`

## 1. Purpose

Define a versioned, machine-readable evidence contract for reporting facility electricity, operational greenhouse-gas emissions, and workload-level energy efficiency. The same source records should support:

1. California-style organizational GHG inventory preparation;
2. EU data-center energy reporting preparation;
3. EIS electronic-versus-photonic workload comparisons; and
4. engineering analysis of scheduling, consolidation, placement, memory movement, utilization, and idle power.

This contract is an engineering data model. It is not a legal interpretation, regulatory filing, assurance opinion, or certification of compliance.

## 2. Governing measurement objective

EIS evaluates **accepted useful work per joule**, and the reciprocal **joules per accepted useful unit**. Tokens per second, requests per second, TOPS, and optical-only energy may be useful diagnostics, but none alone establishes system efficiency.

For a declared workload and reporting boundary:

`energy_per_accepted_unit_J = allocated_system_energy_J / accepted_useful_units`

Operational electricity emissions are calculated separately:

`operational_emissions_kgCO2e = electricity_kWh × emission_factor_kgCO2e_per_kWh`

The emission factor must identify its accounting basis, geography, temporal validity, source, and version. Location-based and market-based Scope 2 results are separate views and must not be added together.

## 3. Scope and boundaries

### 3.1 Facility boundary

A facility record identifies a physical site or data center and its operator/owner relationship. Facility electricity records should distinguish, where available:

- total facility electricity;
- IT equipment electricity;
- cooling and environmental control;
- power conversion and distribution losses;
- networking and storage;
- other facility loads.

Do not assume facility overhead is zero or silently omit it. If workload-level facility energy is allocated rather than directly metered, preserve the allocation method, denominator, and source measurements.

### 3.2 Workload boundary

A workload record identifies a reproducible workload class and configuration, including modality, model or algorithm, hardware configuration, software revision, workload definition, precision, and quality criteria.

Initial portfolio priorities are:
- vision inference; and
- text LLM inference.

The schema permits additional workloads, including image generation, speech/audio, video, search, recommendations, and conventional cloud services.

### 3.3 System energy boundary

Where relevant, include accelerators, host CPUs, memory, storage, networking, optical sources/lasers, modulators, drivers, detectors, ADC/DAC, control electronics, calibration/reconfiguration, power delivery, cooling, and host orchestration.

A record must state its boundary. Component-only, IT-only, and facility-level measurements must not be represented as equivalent.

## 4. Evidence classes

Use explicit evidence classifications:

- `MEASURED`: instrumented observation with meter/instrument identity and calibration context where available.
- `SOURCE_REPORTED`: value reported by an external source.
- `SOURCE_DERIVED`: value calculated from cited source data.
- `CALCULATED`: deterministic calculation from identified inputs and method.
- `ALLOCATED`: apportioned value with a declared allocation method.
- `SIMULATED`: simulator/model output, not a physical measurement.
- `ASSUMED`: explicit assumption; never silently promoted to measured.
- `UNKNOWN`: unavailable or not yet established.

Unknown values remain null/unknown, never zero by default. Preserve uncertainty and data-quality limitations.

## 5. Emissions accounting

The contract records emission factors independently from energy measurements. Each factor must include:

- kg CO2e per kWh;
- geography and grid/market scope;
- location-based or market-based basis where applicable;
- applicable period or timestamp range;
- source organization, document/URL identifier, publication/version date;
- gas coverage and GWP basis when supplied;
- contractual instrument evidence for market-based claims, where applicable.

Do not invent factors. A factor must be traceable to an authoritative source or explicitly marked illustrative/test-only. Renewable-energy claims require supporting instrument and matching rules; a renewable percentage alone is not proof of zero emissions.

Scope 1, Scope 2, and Scope 3 are distinct inventory categories. Electricity emission-factor calculations support Scope 2 views. Direct-emissions activity records support Scope 1 calculations for declared sources such as stationary/mobile combustion and refrigerant leakage. Scope 3, embodied hardware emissions, upstream energy, and other value-chain categories are not automatically quantified by this contract. Every direct-emissions factor must state its activity unit, source, and evidence.

## 6. Accepted useful work

Every workload result must define what counts as accepted useful work. At minimum record:

- offered, attempted, completed, rejected, and accepted counts where available;
- quality metric(s), threshold(s), evaluation dataset/workload version;
- service constraints such as latency, throughput, availability, and precision;
- failure/retry handling;
- measurement period and workload configuration.

Accepted work must satisfy the declared quality predicate. Failed, rejected, or low-quality outputs must not be counted as accepted useful work. Energy consumed by failed work, warm-up, idle periods, calibration, and reconfiguration should remain visible in the relevant energy records or allocation method.

## 7. EU data-center readiness fields

The facility schema reserves fields for data-center reporting preparation, including installed and rated IT power, total and computer-room floor area, data-center type and structure configuration, local administrative unit code, entry-into-operation date, energy and backup-generator consumption, UPS/PDU measurement basis, electrical/cooling redundancy, water and potable-water input, waste-heat reuse and temperature, IT intake-air set point, renewable energy, server/storage capacity, and incoming/outgoing traffic bandwidth and volume. EU Regulation 2024/1364 also requires retention of measurement-point and measurement-device records for at least ten years. The schema stores a retention-period field but does not itself enforce records management.

These fields do not by themselves establish applicability or compliance with EU law. Applicability depends on the legal entity, facility, threshold, reporting year, and current implementing requirements. Keep source and reporting-period provenance for every submitted value.

## 8. Data integrity and provenance

Every record has a stable identifier, schema version, reporting period, and evidence references. Evidence references should identify an immutable artifact or source, content hash where available, collection method, timestamp, responsible party, and evidence class. For EU data-center measurement points, retain the measurement point and device identity, calibration context where available, and records for the legally required retention period.

Derived values must preserve links to their input records and calculation method/version. Corrections should create a new version or superseding record; do not silently overwrite historical evidence.

## 9. Required validation gates

The initial CI gate should validate:

1. JSON syntax for all fixtures;
2. conformance to the pinned JSON Schema draft;
3. stable identifiers and required provenance fields;
4. non-negative energy and count values;
5. unit consistency and emission-factor basis;
6. separation of location-based and market-based results;
7. no substitution of unknown/null values with zero;
8. accepted-work denominator and quality predicate presence;
9. test fixtures explicitly marked as illustrative and not real emissions evidence.

A schema-valid record is not automatically a verified measurement, accurate inventory, legal filing, or hardware qualification.

## 10. Initial deliverables

- `contract.md`: normative engineering intent and boundary rules.
- `report.schema.json`: machine-readable record schema.
- `example-illustrative.json`: synthetic fixture for schema and pipeline testing only.

## 11. Versioning and change control

This draft starts at v0.1.0. Breaking changes to required fields, units, meanings, or accounting semantics require a major version increment. Additive optional fields may use a minor increment. Editorial clarifications without semantic change may use a patch increment.

Human review is required before freezing the contract. No regulatory applicability conclusion, emission factor, or physical performance claim is implied by schema acceptance.


## 12. Review status and known limitations

The initial review found three separate readiness dimensions:

- **California corporate GHG inventory:** the model now distinguishes direct Scope 1 activity records from purchased-electricity Scope 2 calculations. The model is not a CARB submission template and does not determine reporting-entity applicability, consolidation, assurance, or filing compliance.
- **EU data-center reporting:** additional facility fields have been reserved for the indicators and site metadata in Delegated Regulation (EU) 2024/1364. The schema is not a complete transcription of every reporting instruction or national reporting-system interface.
- **EIS workload engineering:** workload-level accepted-work, energy-boundary, and evidence records are retained as engineering metrics. A valid comparison still requires matched workload, quality, precision, service constraints, measurement period, and system boundary. Energy allocation must not silently omit calibration, idle, failed-work, host, memory, networking, or cooling costs.

This contract remains a draft. Regulatory mapping must be checked against the applicable reporting year and current national implementation before use for a filing.
