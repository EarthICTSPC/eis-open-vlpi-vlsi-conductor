# EIS-PERFORMANCE-BIN-AND-MARKET-PROFILE-CONTRACT-001

**Status:** Draft research contract  
**Version:** 0.1  
**Date:** 2026-12-18  
**Parent context:** `EIS-COMMON-VLPI-COMPONENT-TEST-CONTRACT-001`  
**Scope:** Functional identity, multidimensional performance qualification, market-specific performance profiles, and device/population bin assignment.

## 1. Purpose

EIS Conductor must support cases where the same function is intentionally offered at different performance levels for different markets. A component, chip, or system may be functionally equivalent across embodiments while differing in speed, latency, memory capacity, bandwidth, power, stability, or other qualified resources.

Performance binning is therefore a first-class qualification outcome. It is not a substitute for functional acceptance, and it must not collapse a multidimensional performance vector into an unexplained scalar score.

This contract defines how EIS:
- separates functional identity from performance capability;
- declares versioned market profiles and their required operating envelopes;
- evaluates measured performance against those profiles;
- assigns one or more evidence-backed bins to a device or a defined population;
- preserves restrictions, uncertainty, provenance, and requalification history.

This is a contract and data-model proposal. It does not establish numeric thresholds, qualify a device, select a market, or authorize measurement, simulation, fabrication, or commercial release.

## 2. Governing principle

**Same function; independently qualified performance classes.**

Functional equivalence answers: *Does this embodiment implement the declared function under the declared functional contract?*

Performance qualification answers: *Which declared operating points and performance envelopes does this particular device or population demonstrably satisfy?*

Market assignment answers: *Which versioned customer/application profile is satisfied by that evidence?*

These are distinct decisions. A functional PASS does not imply any performance-bin PASS. A performance-bin PASS does not imply qualification for an untested market profile or operating point.

## 3. Qualification layers

The Conductor shall preserve at least five separate layers:

1. **Functional contract** — operation, interface semantics, correctness conditions, and functional domain.
2. **Performance vector** — measured or derived metrics, each with units, conditions, uncertainty, and provenance.
3. **Market profile** — versioned requirements and guard bands for a named application/market class.
4. **Bin assignment** — a decision linking a specific device or population to a profile version and its evidence.
5. **Commercial/product mapping** — optional mapping from qualified bins to a product SKU, service tier, or customer offer. Commercial naming must not alter the underlying evidence or decision.

A market profile may impose requirements on only a subset of the available performance vector, but omitted metrics must remain visible; they are not thereby zero, unlimited, or qualified.

## 4. Functional identity and performance variation

Two devices may share:
- the same logical function and functional contract;
- the same design intent and component role;
- the same external interface semantics;

while differing in:
- maximum qualified operating frequency or throughput;
- latency and latency distribution;
- usable memory capacity or memory bandwidth;
- sustained versus burst performance;
- power and energy per accepted useful operation;
- thermal headroom, drift, stability, or duty-cycle limits;
- operating-domain coverage and supported environmental conditions.

The Conductor must not infer functional equivalence from similar performance, nor infer equal performance from common design intent, nominal datasheet values, a shared PDK, or a common foundry.

## 5. Performance vector

The canonical vector is extensible and metric-specific. Candidate dimensions include:

| Dimension | Examples of measurands | Required qualification context |
|---|---|---|
| Speed / throughput | accepted operations/s, frames/s, samples/s, sustained rate | workload, precision, concurrency, duty cycle, input/output definition |
| Latency | end-to-end and component latency; median and tail quantiles | start/stop events, queueing, load, sample count, timing system |
| Memory capacity | usable on-chip or local capacity; addressable working set | allocation rules, ECC/reserved space, workload residency |
| Memory bandwidth | sustained read/write or effective bandwidth | access pattern, read/write mix, contention, burst/sustained distinction |
| Power | static, dynamic, peak, sustained electrical power | measurement boundary, rail coverage, voltage, temperature, activity |
| Energy efficiency | joules per accepted useful operation | useful-work definition, rejected/invalid work, full declared boundary |
| Stability | drift, repeatability, hysteresis, recalibration interval | time, temperature, operating history, calibration epoch |
| Operating envelope | wavelength, temperature, input power, frequency, control range | exact domain, exclusions, evidence coverage |
| Reliability / availability | error rate, uptime, recovery behavior | test duration, population, failure definition and censoring |

For VLPI components, the performance vector shall retain the common component contract's optical/electrical measurands, including complex transfer, loss, amplitude/phase range, tuning resources, settling, hysteresis, drift, crosstalk, bandwidth, and uncertainty. For electronic companions, it may include compute throughput, memory capacity/bandwidth, latency, and power.

No metric is comparable until its definition, units, reference planes, workload, conditions, and measurement boundary are fixed.

## 6. Market profiles

A market profile is a versioned, machine-readable acceptance contract. It declares:
- stable profile ID and version;
- intended application class and workload identifier/version;
- required functional contract/version;
- required operating points and domain;
- required metrics, units, aggregation method, and limits;
- guard bands and uncertainty policy;
- sustained/burst and typical/worst-case semantics;
- required population scope (single device, sampled lot, or production population);
- required environmental, reliability, and lifecycle conditions;
- exclusions and unqualified dimensions;
- approval identity and effective date.

Profiles are not inferred after seeing device results. Thresholds and guard bands must be frozen before qualification data are evaluated, except through a versioned profile revision with explicit change history.

Illustrative profile families (names only; no thresholds are implied):
- **EDGE-COMPACT** — constrained memory and power envelope, with declared minimum useful throughput and latency.
- **EDGE-REALTIME** — bounded latency and sustained operation under a defined thermal/power envelope.
- **DATACENTER-THROUGHPUT** — higher sustained throughput and memory bandwidth under a declared rack/system boundary.
- **DATACENTER-EFFICIENCY** — energy per accepted useful operation with throughput and quality floors.
- **GENERAL-FUNCTIONAL** — functional acceptance without claiming a premium performance class.

These are candidate profile names, not approved EIS market segments or product commitments. Real profile definitions require workload evidence and business approval.

## 7. Bin model: multidimensional, profile-relative, and versioned

A bin is not necessarily a single ordinal ranking. It is a qualification result against a named profile and version.

The same device may:
- qualify for more than one compatible market profile;
- qualify for one profile but not another;
- pass functional acceptance but qualify for no performance profile;
- qualify only with restrictions on temperature, duty cycle, frequency, memory allocation, or calibration validity.

The same functional design family may produce devices assigned to different bins. A device may be restricted to a lower or narrower bin without changing its functional identity.

Where a business requires familiar speed/memory grades, those grades shall be represented as explicit profile predicates, for example:
- speed class predicate: sustained throughput and latency requirements;
- memory class predicate: usable capacity and bandwidth requirements;
- combined grade: conjunction of the required predicates plus mandatory functional and reliability conditions.

Do not use a single weighted score to trade away a mandatory requirement. If a product requires both a minimum speed and a minimum memory capacity, passing one cannot compensate for failing the other.

### 7.1 Bin assignment states

Each profile evaluation returns one of:
- **QUALIFIED** — all mandatory profile predicates pass with required guard bands and evidence.
- **NOT_QUALIFIED** — one or more mandatory predicates demonstrably fail.
- **INCONCLUSIVE** — evidence, sample size, uncertainty, or measurement-system capability is insufficient.
- **OUT_OF_DOMAIN** — requested point lies outside the qualified operating domain.
- **RESTRICTED** — profile is met only within explicitly recorded restrictions; this is not equivalent to unrestricted QUALIFIED.
- **NOT_EVALUATED** — no evaluation has been performed.

A profile may also include non-mandatory informational metrics. These must not alter the decision unless the profile version explicitly makes them mandatory.

### 7.2 No silent re-binning

Every assignment is immutable and versioned. New evidence may create a new assignment and supersede the current commercial mapping, but must not erase the historical decision. Revocation, downgrade, upgrade, expiry, and restriction require a reason, authority, timestamp, and evidence reference.

## 8. Device bins versus population bins

The Conductor must distinguish:
- **device-level qualification** — evidence for one identified die/device/package;
- **sample-set qualification** — evidence for a declared set and sampling method;
- **lot/wafer/population qualification** — evidence supporting a population-level claim under a documented statistical plan.

A single device's high-speed result cannot establish that an entire lot is a high-speed population. Likewise, a population-level yield claim cannot guarantee every individual device meets the same point unless the acceptance contract defines and supports that guarantee.

Population claims require declared sampling frame, lot/wafer/site coverage, sample selection, exclusions, measurement-system capability, statistical model, confidence/coverage, tail treatment, and process-stability evidence. Six-sigma or yield claims require their own substantiation; they are not implied by this contract or by a small demonstration sample.

## 9. Cross-fab and cross-embodiment application

The common-performance-intent principle from `EIS-COMMON-VLPI-COMPONENT-TEST-CONTRACT-001` remains in force.

Different fabs may use different legal geometries, materials, PCells, heater designs, electrode stacks, and process flows. The Conductor compares them against the same versioned functional and market-performance contracts at common declared external operating points where meaningful.

A fab-specific embodiment may qualify for one performance bin and not another. The Conductor must not:
- force identical geometry or internal control values across fabs;
- treat PDK compliance as application-performance qualification;
- shrink the common operating domain after results are known;
- compare metrics with different boundaries or definitions as if equivalent;
- transfer a device's bin to another lot, process revision, package, or calibration epoch without an explicit applicability rule and evidence.

If a process cannot cover a required operating point, record OUT_OF_DOMAIN or NOT_COVERED. Do not hide the gap by changing the profile post hoc.

## 10. Evidence and provenance required for an assignment

Each assignment must bind:
- profile ID/version and canonical profile digest;
- functional contract ID/version;
- design-intent ID/version;
- exact embodiment/layout hash;
- foundry, process, process revision, PDK ID/version, run and constraint-package identity;
- device ID or population scope and sampling-plan identity;
- measurement-system identity and qualification state;
- instrument serials, software/firmware, configuration, recipe, calibration;
- operating conditions, environment, load, workload and duty cycle;
- raw evidence hashes and derived-result hashes;
- metric definitions, units, reference planes, aggregation and uncertainty;
- checker/evaluator ID and version;
- decision, restrictions, exclusions, reviewer/approver, timestamp, and supersession links.

Raw, corrected, and derived values must remain distinguishable. A profile evaluator must not silently replace raw observations with corrected or model-derived estimates.

## 11. Measurement-system and uncertainty gates

A performance bin is only as trustworthy as the measurement system supporting it.

Before a metric can support a bin, its measurement method must declare and qualify applicable factors such as:
- calibration traceability and validity;
- bandwidth, timebase, trigger, sampling and quantization;
- fixture, probe, cable, coupling and reference-plane effects;
- repeatability, reproducibility and gauge R&R;
- environmental stability and thermal settling;
- drift, hysteresis, operator and recipe effects;
- uncertainty budget, coverage factor and guard-band rule;
- invalid-run, outlier, missing-data and retest policies.

If measurement uncertainty overlaps a mandatory threshold under the profile's decision rule, the result is INCONCLUSIVE or RESTRICTED, not an optimistic PASS. This is particularly important when claimed differences are small relative to instrument or fixture uncertainty.

## 12. Lean and deterministic Conductor responsibilities

Lean and deterministic evaluators can check:
- profile schema/version and canonical digest;
- identity bindings across function, embodiment, process, device/population, calibration epoch and evidence;
- metric units, dimensional consistency, required fields and domain inclusion;
- predeclared predicate logic, guard-band application and decision-state consistency;
- completeness of provenance and authorization records;
- immutable assignment history and supersession links.

They cannot, by formal proof alone, establish:
- that a sensor or instrument measured physical reality correctly;
- that calibration is truthful or traceable;
- that a sample represents a production population;
- that the process is stable or a tail distribution is valid;
- that a model accurately predicts unmeasured points;
- that a market requirement is commercially appropriate.

Physical validity remains an evidence qualification problem. The Conductor proves that the declared decision follows from the qualified evidence and contract; it does not manufacture truth from a schema.

## 13. Relationship to component error certificates

A component error certificate remains bound to a component's exact embodiment, process/PDK revision, domain, calibration epoch, metrics, norm/reference plane, uncertainty, and evidence.

A performance-bin assignment consumes one or more such certificates plus any system-level workload evidence required by the market profile. It does not replace component certificates or system error composition.

The dependency is:

`qualified component evidence -> component certificate -> system composition/workload evidence -> market-profile evaluation -> device or population bin assignment`

A bin assignment must record all upstream certificate and evidence identities so that invalidation or revision can be propagated.

## 14. Workload derivation for EIS video/VLPI

For `EIS-VIDEO-VSR4-REDS4-001`, market-profile requirements must be derived from the declared restoration workload and its acceptance criteria, not from a generic “TOPS” number.

Candidate dimensions include:
- accepted restored frames/s at the required quality floor;
- end-to-end latency and temporal-window completion behavior;
- working-set and activation memory capacity;
- memory bandwidth and data movement;
- energy per accepted restored frame;
- optical/electrical operating envelope and calibration stability;
- complete-system boundary and electronic companion cost.

The existing six-frame, 64×64, 120-channel, six-head trace profile is a diagnostic profile, not a complete workload definition or market threshold. REDS4/VRT asset custody, licensing, and runtime authorization remain separate gates. No benchmark, GPU run, simulation, or paid compute is authorized by this document.

## 15. Required next derivation

The next engineering artifact should derive a **workload-to-market-profile requirements matrix** without inventing numerical thresholds.

For every candidate profile and metric, record:
- workload/customer consequence;
- exact metric definition and unit;
- operating conditions and aggregation;
- required evidence source;
- whether the metric is mandatory, optional, or informational;
- proposed threshold owner and approval state;
- uncertainty/guard-band method;
- unresolved data and decision consequence.

Until requirements are approved, thresholds remain `TBD` and profile status remains `PROPOSED`.

## 16. Non-authorization and exclusions

This document does not authorize:
- foundry contact, PDK access requests, NDA execution, or data sharing;
- paid tools, simulation, GPU execution, dataset/checkpoint acquisition;
- measurement, test-chip design freeze, tapeout, fabrication, packaging, or production;
- fab write/control, calibration changes, or autonomous process adjustments;
- product launch, market claims, speed/memory grade claims, or six-sigma/yield claims.

All such actions require separate explicit human approval and applicable legal, commercial, safety, and technical gates.

## 17. Acceptance criteria for this contract artifact

This artifact is ready for review when reviewers can confirm:
1. functional acceptance is separate from performance qualification;
2. performance is represented as a multidimensional vector with explicit metric semantics;
3. market profiles are versioned and frozen before result evaluation;
4. bins are profile-relative, may be multiple per device, and preserve restrictions;
5. device-level and population-level claims are distinct;
6. cross-fab geometry remains fab-specific while performance intent is common;
7. uncertainty and measurement-system qualification can force INCONCLUSIVE;
8. assignment provenance and history are immutable and traceable;
9. Lean's proof boundary is explicit and does not overclaim physical truth;
10. numeric thresholds, market choices, and physical qualification remain unresolved until separately approved.

---
**End of draft contract.**
