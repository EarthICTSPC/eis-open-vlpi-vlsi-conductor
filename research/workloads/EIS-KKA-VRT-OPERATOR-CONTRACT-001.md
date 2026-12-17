# EIS-KKA-VRT-OPERATOR-CONTRACT-001

**Status:** Draft contract; not runtime evidence or a hardware specification  
**Version:** 0.1  
**Date:** 2026-12-17  
**Workload:** `EIS-VIDEO-VSR4-REDS4-001`  
**Reference implementation:** VRT, pinned commit `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`  
**Diagnostic target:** `model.stage1.residual_group1.blocks[0].attn`  
**Diagnostic slice:** six-frame window; 64×64 spatial crop; 120 channels; six heads  
**Related work:** PR #120 (REDS4 G1 execution), PR #126 (KKA–VRT TMSA operator-boundary audit), PR #127 (G1.1 trace instrumentation)

---

## 1. Purpose and non-goals

This contract defines the mathematical, data, evidence, and acceptance boundary for evaluating a KKA candidate against the pinned VRT temporal mutual self-attention (TMSA) implementation.

It is a handoff contract between workload characterization (G1) and candidate operator evaluation (G2). It does not claim that KKA is equivalent to VRT attention, that SoftMax can be omitted without a quality cost, or that any photonic device/topology has been selected.

**Non-goals:**

- selecting MZI, MRR, SOA-assisted, or other physical topology;
- specifying a fabricated layout, pad count, optical power budget, or device dimensions;
- authorizing dataset/checkpoint downloads, paid GPU use, Tidy3D/FlexCompute simulation, or hardware procurement;
- changing Track A / PR #115 or Lean Issue #117;
- claiming full REDS4 restoration quality from a single attention slice;
- claiming energy, latency, CO₂e, or physical timing improvements without measured evidence.

The contract is normative for the evidence and interface needed to make a later decision. Values not yet acquired remain explicitly `PENDING`, `UNKNOWN`, or `NOT_RUN`.

## 2. Separation of contract, Task, and Result

Three artifacts must remain distinct:

1. **Operator contract (this document):** defines required semantics, boundaries, invariants, evidence, and gate rules.
2. **Task envelope:** identifies one proposed execution, its immutable inputs, configuration, authorization, and requested measurements.
3. **Result envelope:** records what actually ran, artifact hashes, outputs, measurements, deviations, and gate disposition.

A Task cannot weaken this contract. A Result cannot promote an assumption to a measurement without a verifiable artifact and provenance record. The deterministic gate—not an LLM assertion—computes ACCEPT / REJECT / INCONCLUSIVE from validated evidence.

## 3. Reference workload and provenance

### 3.1 Pinned reference

- Repository: `JingyunLiang/VRT`
- Commit: `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`
- Task: `001_VRT_videosr_bi_REDS_6frames`
- Diagnostic module path: `model.stage1.residual_group1.blocks[0].attn`
- Diagnostic slice requested: six-frame window, 64×64 spatial crop, 120 channels, six heads.

The values above identify the intended diagnostic configuration; they do not assert that a runtime trace has been collected or that the selected module receives exactly these shapes at every internal call. Actual tensor shapes, window partitioning, padding, token counts, and call counts MUST be captured from the pinned runtime and checked against the declared configuration.

### 3.2 Required input custody

A runtime Task MUST identify, at minimum:

- VRT repository URL, exact commit, and source-tree digest;
- REDS4 low-quality input fixture identifiers and SHA-256 digests;
- ground-truth fixture identifiers and SHA-256 digests, when quality metrics are requested;
- VRT checkpoint and SpyNet checkpoint identifiers, byte sizes, SHA-256 digests, and rights/authorization references;
- Python, PyTorch, CUDA/driver (if applicable), dependency lock, hardware/runtime identity;
- exact command, environment, model configuration, tile/window parameters, and deterministic settings.

No artifact is considered verified merely because its filename, release URL, or expected byte size matches. Missing digests remain `HASH_NOT_PINNED`; mismatches are a hard failure.

**Rights gate:** VRT source code is identified as CC BY-NC 4.0 at the pinned commit. The commercial-use status of the VRT and SpyNet checkpoint assets has not been established. Real execution in EIS commercial R&D remains blocked until documented rightsholder permission or legal clearance covers all required code and artifacts. This contract does not itself grant that permission.

### 3.3 G1 trace status

The G1.1 trace-hook synthetic CI is validated by Actions run #18 on commit `34005c0048b18c7e33edceb28f967d249c9aa8e7`. This validates synthetic hook behavior and test execution only.

The real VRT trace, REDS4 data custody, checkpoint custody, and measured quality/energy remain `NOT_RUN` or `PENDING` until attached, hash-verified runtime artifacts exist.

## 4. Operator semantics and boundary

### 4.1 Reference TMSA paths

The reference attention module has distinct logical paths that MUST NOT be collapsed in trace interpretation:

- **Self-attention:** Q/K/V from the self projection; scaled QKᵀ; applicable relative-position bias and shifted-window mask; SoftMax; probability-weighted V.
- **Mutual cross-half path 1:** query from the second token half and key/value from the first token half.
- **Mutual cross-half path 2:** query from the first token half and key/value from the second token half.

For a mutual-attention module, preserve the trace call identity and token-half index ranges. Do not infer semantics from call count alone without checking the pinned source and runtime trace.

### 4.2 Candidate disposition vocabulary

Every operation or sub-stage MUST receive exactly one current disposition:

- `REPLACED_BY_KKA`: explicitly included in the proposed KKA replacement boundary; equivalence/approximation obligations apply.
- `RE_SCOPED_TO_SCHEDULE`: represented by a separately specified operand schedule or dataflow transformation; semantic correspondence must be documented.
- `ELECTRONIC_COMPANION`: remains electronic and outside the claimed KKA replacement boundary.
- `UNRESOLVED`: disposition has not been justified; prevents ACCEPT.

The initial disposition is a proposal, not a measured result:

| Reference operation | Initial candidate disposition | Required clarification |
|---|---|---|
| Q/K/V projections (`qkv_self`, `qkv_mut`) | `ELECTRONIC_COMPANION` or `UNRESOLVED` | Define whether projections are retained, fused, or separately mapped; record exact weights and tensor layouts. |
| Scaled QKᵀ | `REPLACED_BY_KKA` (candidate only) | Define operands, scale factor, accumulation, complex/real representation, normalization, and output shape. |
| Relative-position bias | `ELECTRONIC_COMPANION` / `RE_SCOPED_TO_SCHEDULE` | Identify which calls use it and how its additive effect is represented. |
| Shifted-window mask | `ELECTRONIC_COMPANION` / `RE_SCOPED_TO_SCHEDULE` | Define mask semantics and prove masked interactions cannot leak into valid outputs. |
| SoftMax probability normalization | No electronic SoftMax in the KKA replacement path | Define the alternative KKA observable and its downstream meaning; no equivalence is presumed. |
| Probability-weighted V | `REPLACED_BY_KKA` (candidate only) or `UNRESOLVED` | Define exact V operand, reduction, output shape, scaling, and numerical contract. |
| Mutual cross-half routing/concatenation | `ELECTRONIC_COMPANION` / `RE_SCOPED_TO_SCHEDULE` | Preserve both directional cross-half calls and ordering. |
| Output projection (`proj`) | `ELECTRONIC_COMPANION` | Capture input/output and establish boundary tensor consumed by projection. |
| Residual, normalization, MLP/GEGLU, window logic | `ELECTRONIC_COMPANION` unless separately justified | Outside the narrow attention replacement claim. |

A disposition MUST be accompanied by rationale, owner, evidence reference, and status. No candidate row is considered implemented merely because it appears in this table.

### 4.3 KKA observable contract

The proposed KKA path MUST define an observable before numerical comparison. The definition MUST state:

- physical/mathematical input quantities and their real/complex domains;
- mapping from each logical operand and schedule step to the KKA input;
- amplitude–phase relationship and permitted operating range;
- the detected/read-out quantity, units, sign, scaling, and calibration convention;
- tensor axes and mapping back to the reference output indices;
- how the observable feeds downstream accumulation, electronic companion logic, and `out_proj`;
- saturation, clipping, quantization, noise, drift, and invalid-input behavior.

Where the EIS balanced-detection convention is used, state it explicitly as `Y = 2R Re(A B*)`; do not silently substitute an imaginary cross-term or another sign convention. This convention is not by itself a complete KKA operator definition.

Every unmeasured physical relationship MUST be tagged `ASSUMED` or `UNKNOWN`; every derived relationship MUST include its derivation and input evidence. A symbol or equation without a defined domain, units, and index mapping is insufficient.

## 5. Operand schedule and asynchronous dataflow

If the candidate uses scheduled operands, the Task MUST identify:

- schedule length (K) and exact step ordering (k = 0,\ldots,K-1);
- per-lane operands (A_m^{(k)}), lane count (M), and shared/broadcast operand (B^{(k)}), if applicable;
- mapping from reference tensor indices to ((opId, stepId, cfgId));
- uniqueness and conservation rules for each operand/token;
- configuration epoch and its associated calibration/alignment record;
- buffer capacities `capA`, `capB`, `capOut`, credit rules, watermark thresholds, and backpressure semantics;
- completion, cancellation, timeout, retry, and duplicate/replay behavior.

The Task/Result identity MUST preserve `opId`, `stepId`, `cfgId`, and configuration epoch. An operand must not be silently reused, dropped, reordered, or associated with a different configuration epoch.

A schedule-only validation may report token counts, credit/watermark events, stalls, and backpressure. These are dataflow observations, not photonic performance or energy measurements. If no schedule checker is run, these fields remain `NOT_EVALUATED`.

## 6. Required trace observables

A real G1 trace MUST capture, where present in the pinned implementation:

- module identity and invocation order;
- input/output shapes and dtypes for `qkv_self`, `qkv_mut`, and `proj`;
- Q, K, and V tensors or reproducible summaries with artifact references;
- raw QK before scaling/bias/mask;
- scaled QK and logits after applicable relative bias and mask;
- SoftMax probabilities in the electronic reference;
- weighted-V result;
- output-projection input and output;
- self vs mutual-cross-half call labels and exact token index ranges;
- model configuration digest, input fixture hashes, checkpoint hashes, runtime metadata;
- diagnostic recomputation vs upstream output difference and tolerance.

Tensor summaries alone are not sufficient for a numerical equivalence claim. Full tensor artifacts or a reproducible, hash-pinned capture/replay path are required for comparisons. Sensitive or large tensor data may be stored as separately referenced artifacts, but each artifact MUST be content-addressed and linked from the Result.

The instrumentation MUST be non-interfering: the instrumented forward path returns the original upstream module output. Synthetic tests establish only this property for tested fixtures; real runtime confirmation remains required.

## 7. Approximation and numerical obligations

Before any candidate comparison, specify:

- reference and candidate tensor shapes, axes, dtype, and precision;
- scale factors and reduction order;
- normalization and any omitted normalization;
- absolute and relative error metrics;
- max, mean, RMS, and percentile error summaries as appropriate;
- numerical tolerances and the rationale for each tolerance;
- amplitude/phase operating range, dynamic range, sensitivity, and calibration assumptions;
- expected error propagation into downstream projection and restoration output;
- failure/drift conditions, including saturation, phase error, amplitude error, noise, quantization, window/head boundaries, and epoch mismatch.

If no defensible tolerance exists yet, mark it `UNKNOWN` and create a bounded unresolved obligation. Do not choose a tolerance after seeing results without recording the protocol change and rerunning under a versioned protocol.

Comparison levels MUST remain separate:

1. **Operator slice:** KKA candidate vs pinned electronic reference at the declared attention boundary.
2. **Block/model:** downstream projection and model response, with unchanged surrounding operations identified.
3. **Workload:** full restoration quality on the specified REDS4 sequences.

An operator-slice pass cannot be promoted to a full-model or workload pass.

## 8. Quality, latency, energy, and CO₂e evidence

For workload-level evaluation, report PSNR, SSIM, and LPIPS separately, with per-sequence and aggregate results, exact evaluation scripts, ground-truth hashes, and metric implementation/version. Do not conflate distortion and perceptual metrics or silently omit a metric.

Latency, energy, and operational CO₂e MUST each include:

- declared measurement boundary and functional unit;
- instrumentation, calibration, sampling interval, and uncertainty;
- all included/excluded components;
- raw or reproducible measurement artifacts;
- provenance tag and evidence reference.

Allowed evidence tags:

- `MEASURED`: directly measured with attached verifiable raw artifact and method;
- `SOURCE_REPORTED`: reported by a cited external source, not measured by EIS;
- `DERIVED`: calculated from identified inputs with reproducible method;
- `ASSUMED`: explicit unverified assumption;
- `UNKNOWN`: not established;
- `PENDING` / `NOT_RUN`: required work not yet performed.

No result may be tagged `MEASURED` without a verified measurement artifact. EIS system energy accounting MUST include, where applicable, optical source, coupling, modulation, tuning, SOA bias, detection/TIA, ADC/DAC and other conversions, control, calibration, clock/synchronization, memory/data movement, and host processing. Report excluded components explicitly. A device-only or optical-core figure is not a complete system result.

Operational CO₂e requires a stated electricity consumption boundary and grid/carbon-intensity geography, time period, and source. Clean-power scenarios MUST be reported separately from energy consumption; a lower carbon intensity does not imply lower energy use.

## 9. Hard constraints and gate logic

### 9.1 Hard REJECT conditions

Return `REJECT` for the submitted candidate/Task if any of the following is established:

- the KKA replacement path inserts or lowers a conventional electronic SoftMax (exponential plus normalization/division producing the probability weighting that the candidate claims to replace);
- the candidate violates declared operand/token uniqueness, conservation, ordering, or configuration-epoch invariants;
- an artifact hash mismatch or tampered input is detected;
- a required authorization is absent but execution is attempted;
- an output is falsely represented as `MEASURED`, or provenance is fabricated;
- the candidate violates a declared mathematical interface or produces invalid/non-finite outputs under the declared valid-input domain.

A SoftMax operation in an adjacent, explicitly retained electronic companion stage does **not** automatically reject the entire workload. It MUST be isolated, justified, and excluded from the claimed KKA replacement boundary. If its location or role is ambiguous, return `INCONCLUSIVE`, not an automatic REJECT.

### 9.2 ACCEPT conditions

`ACCEPT` is scoped to a named gate and version; it is never a blanket statement of physical or commercial qualification.

- **Contract-integrity ACCEPT:** all required definitions, dispositions, schemas, assumptions, and unresolved obligations are explicit and internally consistent.
- **G1 trace ACCEPT:** authorized inputs are hash-verified; the pinned reference runs; required observables are captured; trace integrity and non-interference checks pass.
- **G2 operator ACCEPT:** the KKA candidate satisfies the versioned mathematical/numerical comparison protocol at the operator boundary, with no forbidden electronic SoftMax in the claimed KKA path. This does not establish full REDS4 quality or physical feasibility.
- **Workload ACCEPT:** full workload metrics meet predeclared quality bounds across the required sequences and the complete system measurement boundary is reported. This is still not physical qualification unless device-level evidence is separately obtained.

### 9.3 INCONCLUSIVE conditions

Return `INCONCLUSIVE` when evidence is missing, unauthorized, incomplete, unhashable, not reproducible, or insufficient to decide. Examples include absent runtime trace, unresolved rights, missing checkpoint digest, unknown observable mapping, undefined tolerance, unavailable ground truth, or incomplete energy boundary.

Do not convert `INCONCLUSIVE` into `REJECT` merely because work has not yet been authorized or performed; do not convert it into `ACCEPT` because a plan or synthetic test exists.

## 10. Task envelope requirements

A future machine-readable Task MUST include at least:

- `contract_id`, `contract_version`, `workload_id`, `task_id`;
- immutable source commit and configuration digest;
- input/checkpoint artifact identities, hashes, rights references, and custody state;
- requested module path, diagnostic slice, and exact runtime parameters;
- operator boundary and per-operation disposition version;
- KKA observable specification version;
- schedule identity and epoch rules, or explicit `NOT_APPLICABLE`;
- requested trace/quality/latency/energy measurements;
- declared tolerances and evaluation protocol versions;
- authorization state and explicit prohibited actions;
- deterministic execution environment and network/download policy.

Task schema validation MUST reject unknown or missing required fields as defined by the schema version. It MUST NOT infer authorization from a missing field.

## 11. Result envelope requirements

A future machine-readable Result MUST include at least:

- Task ID and contract version;
- execution status and gate disposition with scope;
- actual source commit, config digest, environment and command;
- actual artifact hashes and custody verification results;
- trace artifact references and trace-schema version;
- actual tensor shapes/dtypes/call labels and deviations from expected values;
- schedule/credit/watermark observations or `NOT_EVALUATED`;
- comparison protocol, metrics, tolerances, and raw artifact references;
- quality, latency, energy, and CO₂e values with evidence tags and boundaries;
- assumptions, uncertainty, exclusions, unresolved obligations;
- failure details and reproducibility instructions.

The Result MUST distinguish requested configuration from observed runtime values. It MUST preserve the raw evidence needed to independently recompute every `DERIVED` value.

## 12. Authorization and repository boundaries

This contract authorizes documentation and schema/test design only. It does not authorize:

- downloading REDS4, VRT, or SpyNet artifacts;
- running the real VRT model or GPU workloads;
- paid cloud/GPU compute or dataset purchases;
- Tidy3D/FlexCompute simulation or paid credits;
- selecting or locking a photonic topology or hardware;
- merging this or related PRs;
- editing Track A / PR #115 or Lean Issue #117.

Track A and Issue #117 remain out of scope. Any future change to these boundaries requires separate explicit authorization.

## 13. Open obligations at v0.1

| ID | Obligation | Initial state | Closure evidence |
|---|---|---|---|
| O-01 | Commercial-use rights for VRT source | `BLOCKED` | Written permission or documented legal clearance |
| O-02 | Commercial-use rights for VRT checkpoint | `BLOCKED` | Explicit license/permission or legal clearance |
| O-03 | Commercial-use rights for SpyNet checkpoint | `BLOCKED` | Explicit license/permission or legal clearance |
| O-04 | REDS4 input and GT bytes/hashes | `PENDING` | Custody manifest and verified local hashes |
| O-05 | Real VRT G1 trace | `NOT_RUN` | Hash-linked trace artifact from authorized execution |
| O-06 | Actual internal tensor shapes/call sequence | `PENDING` | Captured trace checked against pinned source |
| O-07 | Formal KKA observable and operand map | `OPEN` | Versioned mathematical specification |
| O-08 | Numerical error bounds/tolerances | `OPEN` | Predeclared, justified comparison protocol |
| O-09 | Full REDS4 quality evaluation | `NOT_RUN` | Per-sequence PSNR/SSIM/LPIPS artifacts |
| O-10 | Complete system energy/CO₂e boundary | `OPEN` | Metered or reproducible system-level evidence |
| O-11 | Physical timing/calibration/stability | `DEFERRED` | Later measured device/physical evidence |
| O-12 | Asynchronous schedule validation | `NOT_EVALUATED` | Separate deterministic schedule/contract test |

## 14. Immediate next action

Review and version this contract. Then add a separate machine-readable schema and synthetic validation tests for Task/Result envelopes. Do not start real VRT execution until the rights gate, artifact custody, and explicit runtime authorization are satisfied.

---

**Current disposition:** `INCONCLUSIVE` for KKA–VRT equivalence and REDS4 workload substitution. PR #127 synthetic instrumentation CI success is supporting tooling evidence only.
