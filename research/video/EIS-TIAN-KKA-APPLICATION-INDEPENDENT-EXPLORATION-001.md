# EIS-TIAN-KKA-APPLICATION-INDEPENDENT-EXPLORATION-001

**Status:** DRAFT / HYPOTHESIS SPACE / NO ARCHITECTURE SELECTED  
**Version:** 0.1.0  
**Owner:** Earth ICT, SPC

## 1. Objective

Explore whether Tian-inspired coherent interference and KKA-style computation can implement useful suboperations for video workloads, without assuming that the target is VRT's matrix-multiply/SoftMax attention graph.

This is an exploration contract, not a claim that Tian's PTC implements every candidate, that KKA is equivalent to transformer attention, or that any candidate improves video quality, latency, energy or cost.

## 2. Four distinct layers

1. Application function: required mapping from input video/configuration to accepted output video.
2. Algorithmic decomposition: selected graph of mathematical operators realizing that function.
3. Interference operator: exact abstract mapping from encoded operands to readout values.
4. Physical embodiment: concrete circuit with transfer function, loss, noise, controls and readout.

A proof at one layer does not prove the next.

## 3. Tian reference boundary

Tian et al., PhotoniX (2025), DOI 10.1186/s43074-025-00182-7, is a source-reported coherent-interference photonic-transformer reference. It motivates studying programmable coherent fields and interference readout.

Do not infer that a video restoration algorithm is mapped to the PTC; that a 10×1 shape is an application requirement; that 11 MZIs/33 controls are optimal; that reported prototype TOPS/W is complete-system energy; or that matrix multiplication/SoftMax is required by KKA.

Paper-reported details, EIS abstract models, candidate designs, simulations and measured EIS results remain separately labeled.

## 4. Candidate mathematical families

These are independent hypotheses; none is selected or ranked.

### K0 — Pairwise coherent interference

For complex field amplitudes A and B, the ideal balanced cross-term is C(A,B)=2 Re(A conjugate(B)). Sign, conjugation convention, reference plane and detector calibration are normative contract elements.

### K1 — Multi-field superposition

For fields z₁,…,zₙ, coherent summation followed by intensity detection produces self-terms and pairwise cross-terms. State whether self-terms are retained, subtracted, balanced away or separately observed. This is not automatically a dot product.

### K2 — Programmable complex mixing

A configurable network maps input field vector x to Ux, with U an explicit complex transfer matrix and physical constraints. Candidate properties include loss, non-unitarity, phase/amplitude range, calibration and finite precision. Do not assume every U is realizable by a selected PDK/network.

### K3 — Interference feature map

A candidate computes a feature map from encoded inputs and programmed controls, then applies a declared detector observable. Feature map, normalization, output and approximation target must be explicit. Do not call it attention unless the application-level contract establishes that relationship.

### K4 — Tiled/local interference

Partitioned/local interactions may reduce connectivity but introduce truncation/tiling error, boundary effects and possible temporal artifacts. Approximation requires a bound or empirical acceptance test over the declared domain.

### K5 — Hybrid decomposition

Electronic stages may perform nonlinearities, control, buffering, normalization or operations poorly suited to the optical primitive. Evaluate the whole system including conversions, control, memory movement, calibration and fallback.

## 5. Search variables

For each candidate record the exact operator and typed I/O; field encoding and normalization; dynamic data versus static parameters versus dynamic controls; operand addressability/update cadence; complex transfer and detector observable; topology family; loss/noise/dynamic range/precision; electronic companions/conversions; memory/buffering/schedule/synchronization; complete energy boundary and uncertainty; application quality/service impact.

Do not collapse this into TOPS/W or one weighted score. A candidate is non-comparable if mandatory evidence is missing.

## 6. Candidate selection procedure

1. Freeze an application instance and quality/service predicates.
2. Describe at least two algorithmic decompositions where practical.
3. Identify exact mathematical suboperations.
4. Map candidate operations to K0–K5.
5. Derive operand schedule/update cadence from the EIS-authored graph.
6. Define detector observable and numerical error model.
7. State electronic companions and fallback.
8. Estimate symbolic connectivity/control/storage/conversion requirements; mark unknowns.
9. Prove abstract identities and local error obligations in Lean where tractable.
10. Only after explicit approval proceed to simulation or physical characterization.

## 7. Meaning of optimal

There is no architecture-independent optimum. Define a Pareto-feasible set over application quality, accepted useful output rate, end-to-end/tail latency, memory/data movement, complete-system energy per accepted useful output, area, loss, stability, control burden and manufacturability.

A candidate is optimal only relative to a frozen workload, service profile, platform/PDK domain, uncertainty model and objective/constraint set. No scalar ranking may conceal a mandatory constraint failure.

## 8. Explicit non-assumptions

No VRT/REDS4; no Q/K/V; no matrix multiply or SoftMax assumption; no KKA/attention equivalence; no fixed token/window/frame/channel/port count; no fixed 10×1/11-MZI topology; no assumption that patent embodiments were fabricated; no foundry/PDK selection; no energy or quality advantage claim.

## 9. Evidence obligations

For every claim record SOURCE_REPORTED, DERIVED, SIMULATED, MEASURED, ASSUMED or UNKNOWN, with exact evidence identity/domain. A Lean theorem proves only its formal assumptions and conclusion. It does not prove a fabricated circuit implements the abstract operator or that the video application accepts its output.

**Non-authorization:** no source/asset acquisition, execution, GPU, simulation, paid compute, foundry contact/access, measurement, fabrication, tapeout or fab control.
