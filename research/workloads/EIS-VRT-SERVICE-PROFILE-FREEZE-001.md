# EIS-VRT-SERVICE-PROFILE-FREEZE-001

**Status:** PROPOSED / NOT APPROVED — requirements freeze blocked on owner decisions  
**Version:** 0.1  
**Date:** 2026-12-18  
**Parent:** `EIS-WORKLOAD-TO-MARKET-PERFORMANCE-REQUIREMENTS-001`  
**Input:** `EIS-VRT-STATIC-MEMORY-AND-DATA-MOVEMENT-INVENTORY-001`  
**Candidate workload:** `EIS-VIDEO-VSR4-REDS4-001`

## 1. Purpose

Prepare one concrete workload/service profile for approval before any physical performance qualification. This packet deliberately does not invent customer requirements or turn diagnostic settings into production requirements.

**Proposed initial service archetype:** offline/batch video restoration using VRT. This is a candidate to make the approval decision concrete—not a claim that EIS has selected a market, customer, deployment, or product.

The service profile must bind quality, operating point, memory, speed, latency and energy to the same immutable workload identity. All mandatory predicates are conjunctive; a speed pass cannot compensate for a quality or memory failure.

## 2. Candidate profile identity

| Field | Proposed value | Approval status |
|---|---|---|
| Profile ID | `EIS-VRT-OFFLINE-RESTORATION-001` | Proposed |
| Workload | VRT restoration, REDS4 candidate | Proposed; rights/custody unresolved |
| Code | `ed9498a9de21d80cde7449b9ab5d3986e1a3bac83` | Identity recorded; permitted use not cleared |
| Service mode | Offline/batch restoration | Requires product/service owner approval |
| Useful-work unit | One output frame that passes the frozen quality/correctness floor | Proposed |
| Input/output modes | Full-resolution modes, color format, bit depth and frame-rate range | TBD |
| Sequence/boundary semantics | Frame ordering, sequence boundaries, padding, warm-up and flush | TBD |
| Precision | Input, weight, accumulation and output precision | TBD |
| Concurrency | Batch, simultaneous jobs, queue depth and tenant model | TBD |
| Duty cycle | Burst and sustained schedule | TBD |
| Environment | Temperature, cooling, power/clock policy | TBD |
| Deployment boundary | Host, storage, memory, network and accelerator inclusion | TBD |

The existing six-frame / 64×64 / 120-channel / six-head trace is diagnostic instrumentation only. It is not the service operating point and cannot supply production thresholds.

## 3. Mandatory requirement decisions

No numeric threshold is approved in this version. The accountable owners must approve each predicate and its measurement semantics before the profile can become APPROVED_FOR_TEST.

| Requirement | Required frozen predicate | Current value | Accountable approver |
|---|---|---|---|
| Functional correctness | Exact output semantics, frame count/order, reference comparison and failure handling | TBD | Workload owner |
| Quality floor | Separate minimum PSNR, SSIM and LPIPS predicates; per-frame/sequence aggregation and worst-case rule | TBD | Application quality owner |
| Input operating point | Resolution(s), frame rate(s), color/format, sequence length and boundary policy | TBD | Product/service owner |
| Output operating point | Output resolution, frame rate, format, latency/emission semantics | TBD | Product/service owner |
| Memory capacity | Peak live bytes by tier plus explicit headroom/reservation rule | Static inventory incomplete; service limit TBD | Memory architecture owner |
| Memory bandwidth | Sustained read/write requirement by tier and traffic mix | Static inventory incomplete; service limit TBD | Memory architecture owner |
| Accepted throughput | Minimum quality-accepted output frames/s; sustained interval and concurrency | TBD | Systems/performance owner |
| End-to-end latency | Input-availability to accepted-output completion; include queueing, transfers and postprocess | TBD; may be informational for offline batch, subject to approval | Product/service + performance owners |
| Tail/deadline policy | Quantiles or deadline-miss limit and statistical method | TBD; applicability to be approved | Product/service owner |
| Power | Peak/average/sustained limit and named rails/system boundary | TBD | Energy/systems owner |
| Energy | Joules per quality-accepted frame, same interval and complete declared boundary | TBD | Energy/systems owner |
| Reliability | Run completion, recovery and data-integrity requirements | TBD | Service owner |
| Population scope | Single device, sample set, lot, wafer or production population | TBD | Quality/manufacturing owner |
| Measurement uncertainty | Instruments, calibration, uncertainty budget and guard-band decision rule | TBD | Metrology/quality owner |

### 3.1 Quality rule

PSNR, SSIM and LPIPS remain separate predicates. Do not collapse them into a weighted score. The profile must define:
- reference output and preprocessing;
- color space / channel policy;
- per-frame and per-sequence aggregation;
- minimum, percentile and worst-case policy;
- treatment of borders, crops and temporal warm-up;
- whether any metric may be conditional or informational.

No threshold is supplied here because no approved application requirement is present.

### 3.2 Memory rule

The profile memory requirement must be derived in two steps:

1. **Workload demand:** complete static tensor/liveness/data-movement inventory, with source/config hashes and per-tier assumptions.
2. **Service/platform allowance:** explicit capacity headroom for runtime, allocator, concurrency, fragmentation, ECC/reservations, staging and other tenants.

Do not equate the largest single tensor with peak working set. Do not equate peak working set with required installed capacity. Capacity and bandwidth are separate mandatory axes where the service requires both.

### 3.3 Speed and latency rule

Throughput counts only outputs that satisfy the frozen correctness and quality predicates. Define warm-up, queueing, batch/concurrency, sustained duration and thermal state.

For offline/batch restoration, end-to-end completion time and throughput may be the primary service measures; a hard per-frame real-time deadline should not be imposed unless the service owner requires it. If an interactive/live service is selected instead, this profile must be revised rather than quietly reusing offline assumptions.

## 4. Candidate profile freeze record

| Freeze item | Required evidence / decision | State |
|---|---|---|
| Workload identity and code/config hashes | Immutable manifest and permitted-use record | PARTIAL |
| Full input/output contract | Approved I/O modes and sequence semantics | BLOCKED |
| Quality floor | PSNR / SSIM / LPIPS thresholds and aggregation | BLOCKED |
| Static memory demand | Complete source-backed inventory | INCONCLUSIVE |
| Platform memory capacity/headroom | Service requirement by tier | BLOCKED |
| Memory bandwidth | Sustained requirement and access mix | BLOCKED |
| Accepted throughput | Frames/s target and test interval | BLOCKED |
| Latency | End-to-end boundary and SLO or explicit not-applicable rationale | BLOCKED |
| Concurrency/duty cycle | Approved operating schedule | BLOCKED |
| Power/energy boundary | Complete declared boundary and limits | BLOCKED |
| Measurement uncertainty | Qualified protocol and guard bands | BLOCKED |
| Rights and custody | Legal review and authorized asset custody | BLOCKED |
| Human approval | Named accountable approvals and date | BLOCKED |

**Current decision: NOT FROZEN.** This is a prepared approval packet, not a frozen service profile.

## 5. Approval sequence

1. Workload owner approves immutable workload identity, functional contract, I/O modes and frame/temporal semantics.
2. Application owner approves separate quality floors and aggregation rules.
3. Memory architecture owner reviews the completed static inventory and approves capacity/headroom and bandwidth requirements.
4. Product/service owner confirms that offline/batch restoration is the intended service and approves the service operating point.
5. Systems/performance owner approves accepted throughput and latency semantics.
6. Energy/systems owner approves power and complete-system energy boundary.
7. Metrology/quality owner approves measurement capability, uncertainty and guard-band policy.
8. Rights/legal owner clears the exact intended source/assets and use; custody owner approves any required asset staging.
9. Authorized qualification authority records the profile digest and transitions it to `APPROVED_FOR_TEST`.

An agent can prepare evidence and draft requirements; it cannot provide these approvals.

## 6. Qualification gate

Physical performance qualification is prohibited until all of the following are true:
- profile status is APPROVED_FOR_TEST;
- all mandatory thresholds and event boundaries are non-TBD;
- workload/config identity is immutable and rights-cleared;
- memory and data-movement inventory is reviewed;
- measurement system and uncertainty are qualified;
- device embodiment, operating domain and component contracts are identified;
- explicit human approval and funding are recorded.

After qualification begins, the Conductor evaluates every mandatory predicate. Missing evidence is INCONCLUSIVE; a demonstrated mandatory failure is NOT_QUALIFIED; an unsupported operating point is OUT_OF_DOMAIN. No weighted average can mask a failed mandatory predicate.

## 7. Explicit non-authorization

This document authorizes requirements drafting and review only. It does not authorize REDS4/VRT/checkpoint acquisition, license circumvention, runtime execution, GPU benchmarks, paid compute, simulation, physical measurement, foundry engagement, PDK access, tapeout, fabrication, or commercial claims.

---
**End of proposed service-profile approval packet.**
