# EIS-WORKLOAD-TO-MARKET-PERFORMANCE-REQUIREMENTS-001

**Status:** Draft requirements-derivation artifact  
**Version:** 0.1  
**Date:** 2026-12-18  
**Parent:** `EIS-PERFORMANCE-BIN-AND-MARKET-PROFILE-CONTRACT-001`  
**Related:** `EIS-COMMON-VLPI-COMPONENT-TEST-CONTRACT-001`; `EIS-VLPI-ERROR-CERTIFICATE-001`; `EIS-VIDEO-VSR4-REDS4-001`; `EIS-VRT-REDS4-KKA-OPERATOR`  
**Scope:** Derive measurable performance requirements from workloads and candidate market service classes. No numerical bin thresholds are approved by this document.

## 1. Purpose and governing rule

This artifact translates declared workload behavior into candidate market-profile requirements for EIS components, devices, and systems.

The governing rule is:

**Start with accepted useful work and its service constraints; derive speed, memory, latency, power, energy, and operating-envelope requirements from that workload.**

Do not start with a TOPS target, a preferred device geometry, a nominal datasheet grade, or a market label and retrofit a workload around it.

The artifact deliberately separates:
1. workload definition and quality/correctness;
2. functional acceptance;
3. performance measurements;
4. market/service requirements;
5. device and population bin assignment;
6. commercial product mapping.

All thresholds, sample sizes, workload SLAs, customer segments, and commercial names remain proposed or TBD pending evidence and human approval.

## 2. Current evidence baseline and limitations

### 2.1 Primary EIS workload candidate

`EIS-VIDEO-VSR4-REDS4-001` is the current concrete restoration-workload candidate:
- VRT video restoration, using REDS4 sequences 000, 011, 015, and 020;
- 100 frames per sequence in the declared manifest profile (400 frames total);
- pinned VRT code commit: `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`;
- diagnostic trace profile: six-frame temporal window, 64×64 crop, 120 channels, six heads.

The six-frame/64×64 configuration is a diagnostic trace scope. It is not a declaration that the complete restoration workload is only 64×64, nor a production service target.

The REDS4/VRT custody and rights work is separate. Existing verifier and integration tests used synthetic fixture bytes; no real REDS4 archive/checkpoint custody, licensed VRT execution, GPU benchmark, restoration-quality result, latency result, or energy result is established here. The workload remains INCONCLUSIVE for physical/operational performance qualification.

### 2.2 Workload boundaries

For VRT restoration, distinguish:
- full application/service boundary;
- digital compute and memory subsystem boundary;
- candidate KKA-addressable operator boundary;
- complete EIS electronic–photonic system boundary.

The KKA-addressable QK/attention hypothesis is not the whole VRT model. Electronic projections, bias/mask handling, normalization, residual paths, MLP/GEGLU, windowing, memory movement, control, conversion, detection, and host work remain in the accounting boundary unless evidence establishes otherwise.

### 2.3 Additional workload families

Video generation and general transformer inference may be retained as comparator workload families, but they are not interchangeable with VRT restoration. Each requires its own pinned model/version, input/output contract, quality criteria, workload schedule, and energy boundary before numerical comparison or bin assignment.

## 3. Requirements derivation method

For each workload and candidate market profile:

1. Freeze the functional workload contract and model/software identity.
2. Define accepted useful output and quality/correctness floor.
3. Define operating point: input dimensions, temporal/spatial extent, precision, batch/concurrency, duty cycle, environment, and service load.
4. Define speed and latency semantics, including sustained versus burst and tail behavior.
5. Derive memory capacity and bandwidth from an instrumented working-set and data-movement inventory.
6. Define power and energy boundaries, including all required electronic and photonic companions.
7. Define measurement-system capability, uncertainty, sample scope, and retest policy.
8. Freeze profile predicates and guard bands before evaluating candidate devices.
9. Evaluate each device/population independently against each profile.
10. Keep commercial SKU naming downstream of qualification.

If a workload requirement is not known, retain it as TBD and identify the owner/evidence needed. Do not fill a gap with a plausible-looking number.

## 4. Workload contract: required fields

Every workload profile used for qualification must identify:

| Field | Required meaning | Current VRT status |
|---|---|---|
| Workload ID/version | Immutable workload identity | ID known; version/hash set to be pinned in qualification manifest |
| Model/code identity | Repository, commit, checkpoint identity and rights | Code commit identified; checkpoint custody/rights/runtime not cleared |
| Input contract | Resolution, frame count, frame rate, color/format, sequence and boundary behavior | Diagnostic manifest scope known; full service contract TBD |
| Output contract | Output shape, frame count, format, timing and validity | To be frozen |
| Quality/correctness | Required quality metrics and acceptance floors | PSNR/SSIM/LPIPS remain separate; thresholds TBD |
| Temporal behavior | Window size, overlap, padding, warm-up, state/cache behavior | Diagnostic six-frame window known; complete schedule needs validation |
| Spatial behavior | Crop/tile/whole-frame dimensions and overlap | Diagnostic 64×64 crop only; production dimensions TBD |
| Precision | Input, accumulation and output precision | To be pinned |
| Concurrency | Batch, streams, tenants, queue depth and contention | TBD |
| Duty cycle | Burst and sustained activity profile | TBD |
| Service boundary | Included compute, memory, host, network and I/O | To be declared per profile |
| Environment | Temperature, power/clock policy, cooling and ambient conditions | TBD |
| Useful-work denominator | Accepted output units, excluding invalid/rejected work | Candidate: quality-accepted restored frames |

No speed or energy claim is valid without a frozen workload contract and useful-work denominator.

## 5. Candidate market/service archetypes

These are requirements archetypes for analysis, not approved EIS markets or products.

| Candidate profile ID | Service need | Likely mandatory dimensions | Important trade-off |
|---|---|---|---|
| `EDGE-MEMORY-CONSTRAINED` | Execute a defined workload within a tight local memory/power envelope | usable memory capacity, peak working set, power, minimum useful throughput, functional quality | lower capacity/power may constrain throughput or resolution |
| `EDGE-REALTIME` | Meet a bounded response deadline under sustained local operation | end-to-end latency/tail, sustained throughput, quality, thermal stability, memory | predictable latency may matter more than peak throughput |
| `DATACENTER-THROUGHPUT` | Maximize accepted workload throughput under declared system constraints | sustained throughput, memory bandwidth/capacity, quality, availability, power envelope | aggregate throughput can hide poor tail latency or energy |
| `DATACENTER-EFFICIENCY` | Deliver accepted useful work with low energy under a throughput floor | joules/accepted frame or operation, throughput floor, quality, full-system power | efficiency cannot be claimed by dropping required throughput or quality |
| `GENERAL-FUNCTIONAL` | Demonstrate function without claiming a premium performance class | functional correctness and declared minimum operating envelope | not a speed/memory premium bin |

Market profiles may overlap. One device may qualify for multiple profiles; there is no requirement that the profile list form a single exclusive ranking.

## 6. Workload-to-market requirements matrix

The following matrix identifies what must be measured and why. It does not set numeric thresholds.

| Metric / requirement | Workload consequence | Candidate profile applicability | Definition to freeze | Evidence needed | Status / owner |
|---|---|---|---|---|---|
| Functional correctness | Wrong or missing frames invalidate speed claims | All | Output semantics, frame count/order, deterministic/reference comparison policy | Pinned reference implementation, test vectors, output hashes and review | REQUIRED; workload owner; thresholds TBD |
| Restoration quality | Faster output is useless if quality falls below requirement | All VRT profiles | PSNR, SSIM, LPIPS separately; aggregation by frame/sequence and worst-case policy | Same-input reference comparison, fixed preprocessing, per-frame metrics | REQUIRED; application owner; thresholds TBD |
| Accepted throughput | Determines useful service capacity | All; especially throughput profile | Quality-accepted restored frames/s; count only accepted outputs; specify concurrency and sustained interval | Instrumented end-to-end run, workload manifest, clock/load records | REQUIRED; service owner; target TBD |
| Burst throughput | Determines short-burst responsiveness but may not predict sustained service | EDGE and datacenter profiles as applicable | Frames/s over declared burst window, warm/cold state and queue conditions | Repeated burst traces and state capture | CONDITIONAL; profile owner; TBD |
| Sustained throughput | Determines continuous service capacity and thermal equilibrium | Realtime, throughput, efficiency | Frames/s over a predeclared steady-state interval and duty cycle | Long-duration run, thermal/power logs, valid-run criteria | REQUIRED for sustained profiles; TBD |
| End-to-end latency | User-visible response time | Realtime; optionally others | Input-availability to accepted-output completion; include preprocessing, queueing, compute, postprocessing and transfers | Timestamped event trace with qualified timebase | REQUIRED for realtime; p50/p95/p99 semantics TBD |
| Window latency | Determines temporal pipeline scheduling and buffering | VRT profiles | Completion time per temporal window, including overlap/reuse and frame emission policy | Per-window trace, schedule and token/frame mapping | REQUIRED for VRT; schedule validation pending |
| Tail latency | Prevents average speed masking deadline violations | Realtime; service-dependent elsewhere | Predeclared quantiles and/or deadline-miss rate with sample count and confidence method | Sufficient repeated workload trials under declared load | REQUIRED for realtime; quantile/limit TBD |
| Usable memory capacity | Determines whether the workload fits without swapping, tiling, recomputation or quality change | Memory-constrained; all profiles as a reported metric | Peak simultaneously resident bytes by memory tier; distinguish usable from physical capacity and reserved/ECC space | Allocator/occupancy trace, tensor lifetime map, memory-tier inventory | REQUIRED for memory-constrained; TBD |
| Working-set high-water mark | Determines minimum capacity needed at each operating point | All VRT profiles | Peak live weights, activations, buffers, state, staging and runtime overhead; report per tier | Runtime allocation trace and liveness analysis | REQUIRED; actual profile TBD |
| Memory bandwidth | Determines whether compute is starved by movement | Throughput, realtime, efficiency | Sustained read/write bandwidth by tier and direction; specify access mix and contention | Hardware counters or qualified interface instrumentation, transfer trace | REQUIRED as reported metric; threshold TBD |
| Data movement volume | Exposes hidden energy/latency costs | All efficiency profiles; diagnostic for others | Bytes transferred across each boundary per accepted frame/window | Memory and interface trace; distinguish on-chip/off-chip and repeated movement | REQUIRED for energy attribution; TBD |
| Power | Constrains thermal design and deployment | Edge, realtime, datacenter | Average, peak and sustained power over named rails and system boundary | Calibrated rail measurements, boundary map, environmental trace | REQUIRED for power-constrained profiles; TBD |
| Energy per accepted frame | Connects system energy to useful work | Efficiency; reported for all | Joules divided by quality-accepted restored frames over same interval and boundary | Integrated power/time trace and accepted-output count | REQUIRED for efficiency; TBD |
| Photonic tuning/control overhead | May erode claimed photonic compute advantage | VLPI embodiments | Heater/control power, tuning energy, settling, recalibration and monitor overhead | Device-level electrical/optical evidence with calibration epoch | REQUIRED for VLPI qualification; no measured EIS result |
| Optical/electrical transfer envelope | Determines whether component can perform required operator over operating domain | VLPI embodiments | Complex transfer, amplitude/phase, loss, bandwidth, crosstalk and uncertainty at declared external operating points | Qualified component test contract and component certificate | REQUIRED before system composition; limits TBD |
| Calibration stability | Determines usable duration and recalibration burden | Realtime and datacenter; reported for all VLPI | Drift/hysteresis versus time, temperature, load and operating history | Repeated measurements, calibration records and epoch linkage | REQUIRED for claims spanning time; TBD |
| Thermal stability | Sustained operation may degrade speed, loss or error | Sustained profiles | Temperature trajectory and performance at thermal equilibrium | Thermal telemetry and correlated performance trace | REQUIRED for sustained claims; TBD |
| Availability / fault behavior | Service class may require continuity and recovery | Datacenter/service profiles | Declared failure, restart, recovery and degraded-mode semantics | Fault-injection and operational evidence under approved scope | CONDITIONAL; service owner; TBD |
| Population consistency | Market bins may be sold across multiple devices/lots | Production/population claims | Distribution and pass fraction for each mandatory metric/profile | Approved sampling plan, measurement-system qualification and statistical analysis | REQUIRED for population claim; not established |
| System boundary completeness | Prevents local accelerator metric being marketed as total-system efficiency | All energy claims | Explicit inclusion/exclusion of laser, coupling, modulator, heater, detector/TIA, ADC/DAC, host, memory, cooling and network as applicable | Boundary diagram and synchronized measurements | REQUIRED; systems/energy owner; TBD |

### 6.1 Mandatory versus reported metrics

A metric may be:
- **MANDATORY** — failure blocks profile qualification;
- **CONDITIONAL** — mandatory only when a declared service condition applies;
- **REPORTED** — must be measured/disclosed but is not a pass predicate;
- **INFORMATIONAL** — useful for engineering but not a qualification claim.

Every profile version must declare this status per metric. No missing metric may silently be treated as passed.

## 7. Speed and memory grades: orthogonal first, combined second

The Conductor should support independent speed and memory qualification axes before creating combined commercial grades.

Illustrative structure only:

| Axis | Candidate class concept | Predicate basis |
|---|---|---|
| Speed | `SPEED_CLASS_n` | accepted sustained throughput, latency/tail, quality floor, operating domain |
| Memory capacity | `MEMORY_CAPACITY_CLASS_n` | usable capacity and peak live working set by memory tier |
| Memory bandwidth | `MEMORY_BANDWIDTH_CLASS_n` | sustained read/write bandwidth under defined access mix |
| Efficiency | `ENERGY_CLASS_n` | energy per accepted useful output with throughput and quality floors |

The index `n` is a placeholder, not an assigned rank or threshold.

A combined grade such as `SPEED_CLASS_n + MEMORY_CAPACITY_CLASS_m` is qualified only if both component predicates pass, along with all mandatory functional, quality, reliability, and operating-domain requirements. Do not average speed and memory into one scalar score.

Capacity and bandwidth must not be conflated. A device can have large memory capacity but insufficient bandwidth, or high bandwidth but insufficient capacity for the target working set.

## 8. VRT/REDS4 operating-point matrix

The initial VRT requirements should be derived in separate layers:

| Operating point | Definition | Current status | Permitted use |
|---|---|---|---|
| Diagnostic trace | Six-frame temporal window; 64×64 crop; 120 channels; six heads | Configuration identified; no real licensed execution evidence | Instrumentation/schema validation only |
| Declared REDS4 manifest scope | Sequences 000, 011, 015, 020; 100 frames each | Manifest/tooling scope identified; real assets not verified in custody | Future controlled benchmark definition after rights/custody gates |
| Full restoration workload | Complete declared frame dimensions, sequence boundaries, preprocessing, output quality and runtime schedule | Not fully frozen in this artifact | Required before production-like performance profile |
| Service deployment point | Resolution, input frame rate, concurrency, latency SLO, memory tier, power/cooling and availability | Unknown; requires market/customer requirements | No bin thresholds can yet be assigned |

Do not extrapolate full-resolution throughput, memory requirements, or energy from the 64×64 diagnostic trace.

## 9. Candidate profile requirement templates

Each profile must fill the following fields before evaluation:

| Field | Required value |
|---|---|
| Profile ID/version | Stable identifier and immutable version |
| Workload ID/version | Pinned workload and model/software/checkpoint identity |
| Functional contract | Exact ID/version and required correctness tests |
| Quality floor | Separate metric predicates and aggregation policy |
| Operating points | Resolution, frame rate, concurrency, precision, duty cycle, environment |
| Speed | Sustained accepted frames/s and burst semantics if relevant |
| Latency | End-to-end and tail policy, if relevant |
| Memory | Usable capacity, working-set limit and bandwidth by tier |
| Power/energy | Declared boundary, peak/sustained power and joules per accepted frame |
| VLPI constraints | Component operating domain and certificate references |
| Population scope | Device, sample, lot, wafer, or production population |
| Uncertainty | Measurement system, uncertainty budget, guard band and decision rule |
| Restrictions | Explicit domain/temperature/duty-cycle/clock/calibration restrictions |
| Approval | Requirement owner, technical approver, commercial approver, date |
| Status | PROPOSED, APPROVED_FOR_TEST, QUALIFIED, SUPERSEDED, WITHDRAWN |

No profile is APPROVED_FOR_TEST until workload identity, metrics, thresholds, uncertainty, and approval roles are complete. No profile is QUALIFIED until the required evidence exists and the evaluator returns the appropriate state.

## 10. Evidence ownership and approval gates

| Requirement area | Evidence producer | Requirement/approval owner |
|---|---|---|
| Workload identity and correctness | Workload/software team | Workload owner |
| Quality thresholds | Application evaluation and reference comparison | Application/product owner |
| Throughput and latency | Instrumented system execution | Systems/performance owner |
| Memory capacity and bandwidth | Runtime allocation, liveness and memory-interface traces | Architecture/memory owner |
| Power and energy boundary | Calibrated electrical measurements and boundary accounting | Energy/systems owner |
| VLPI transfer and tuning | Qualified component characterization | Photonic/device owner |
| Calibration and metrology | Measurement-system qualification | Metrology/quality owner |
| Population and yield | Approved sampling and statistical analysis | Manufacturing/quality owner |
| Market profile and commercial tier | Approved customer/service requirements | Product/commercial owner |
| Final bin assignment | Deterministic Conductor evaluation | Authorized qualification authority |

An agent may prepare a draft or analyze evidence, but cannot approve a market requirement, threshold, profile, or bin on behalf of its accountable owner.

## 11. Deterministic evaluation logic

For each profile:
1. Verify exact workload/profile/version identity and authorization.
2. Verify functional acceptance and quality predicates.
3. Verify that each required operating point is within the qualified domain.
4. Verify evidence custody, measurement-system status, calibration and uncertainty.
5. Evaluate each mandatory metric predicate using the frozen guard-band rule.
6. Apply conjunction across mandatory predicates; no compensating score.
7. Evaluate device versus population scope separately.
8. Emit QUALIFIED, NOT_QUALIFIED, INCONCLUSIVE, OUT_OF_DOMAIN, RESTRICTED, or NOT_EVALUATED with reasons and evidence links.
9. Record immutable assignment history and all upstream certificate references.

Missing evidence or inadequate uncertainty is INCONCLUSIVE. A demonstrated mandatory failure is NOT_QUALIFIED. An unsupported operating point is OUT_OF_DOMAIN. A restricted pass must carry machine-readable restrictions and cannot be represented as an unrestricted qualification.

## 12. Open questions that block numeric thresholds

The following are explicit blockers, not blanks to be filled by guesswork:

1. What customer-visible service is being sold: offline restoration, live enhancement, edge inference, cloud batch, or another workload?
2. What full-resolution input/output modes and frame rates are required?
3. What is the minimum acceptable restoration quality, with PSNR/SSIM/LPIPS handled separately?
4. What are the latency SLO and tail/deadline-miss policy, if any?
5. What concurrency, queue depth, and sustained duty cycle must be supported?
6. Which memory tiers are available, and what portion of the working set must be local/on-chip?
7. What power, cooling, rack, edge-device or thermal envelope applies?
8. What complete-system energy boundary is required for the commercial claim?
9. What device versus population guarantee is being offered?
10. Which market profile requirements have an accountable product owner and explicit approval?

Until these are answered, numeric thresholds and ordinal speed/memory grades remain TBD.

## 13. Recommended next sequence

1. Freeze the full VRT restoration workload contract, without running it: input/output modes, full frame dimensions, precision, temporal schedule, quality metrics and workload identity.
2. Obtain an approved service requirement statement for one initial market archetype.
3. Derive memory working-set and bandwidth requirements from a static tensor/liveness/data-movement inventory before paid execution.
4. Define speed and latency event boundaries and the measurement protocol.
5. Freeze one candidate market profile with numeric thresholds only when its accountable owners approve them.
6. Map profile predicates to common component tests and fab-specific embodiments.
7. Only after rights, custody, funding, and explicit human approvals, acquire physical/runtime evidence.
8. Issue component certificates, compose system error/energy evidence, and assign device/profile bins.

Recommended first target: derive a complete *static* VRT memory and data-movement inventory from pinned source/configuration artifacts, alongside the full workload contract. This can expose capacity/bandwidth bottlenecks without inventing measured performance or authorizing a GPU run. If source artifacts or checkpoint metadata are unavailable, record the exact gap rather than infer tensor sizes.

## 14. Non-authorization

This artifact authorizes documentation and requirements analysis only. It does not authorize:
- downloading/acquiring REDS4, VRT, or checkpoint assets;
- resolving or bypassing VRT licensing restrictions;
- GPU execution, benchmark runs, simulation, paid compute, or tool subscriptions;
- measurement, foundry contact, PDK access requests, or data exchange;
- layout freeze, tapeout, fabrication, packaging, production, or fab control;
- customer commitments, public performance claims, or commercial bin assignments.

All such actions require separate explicit human approval and applicable rights, funding, technical, and governance gates.

## 15. Review acceptance criteria

Reviewers should confirm:
1. workload identity, functional correctness and quality are separated from performance;
2. accepted useful throughput is defined against a quality floor;
3. speed, latency, memory capacity, memory bandwidth, power and energy have unambiguous semantics;
4. diagnostic trace settings are not mistaken for production workload settings;
5. market archetypes are proposals, not asserted customer requirements;
6. speed and memory grades are orthogonal before any combined grade;
7. mandatory predicates use conjunction, not compensating weighted averages;
8. uncertainty, domain and population scope can prevent qualification;
9. numeric thresholds remain TBD until approved by accountable owners;
10. the next static inventory work can proceed without acquiring assets or running compute.

---
**End of draft requirements artifact.**
