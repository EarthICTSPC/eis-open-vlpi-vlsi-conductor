# EIS-KKA-VRT-TMSA-OPERATOR-BOUNDARY-001

**Status:** DRAFT / SOURCE-CODE-AUDITED / RUNTIME-UNVERIFIED  
**Version:** 0.1  
**Workload:** `EIS-VIDEO-VSR4-REDS4-001`  
**Upstream:** `JingyunLiang/VRT`, commit `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`  
**Model task:** `001_VRT_videosr_bi_REDS_6frames`  
**Reference diagnostic configuration:** 6 input frames; 4× VSR; 64×64 low-quality crop; configured embedding dimension 120 in VRT stages 1–7; 6 heads. This is a diagnostic configuration, not a measured full-workload characterization.

## 1. Purpose and decision boundary

This contract defines a source-grounded audit of the VRT attention computation before any KKA substitution, photonic embodiment selection, simulation, or hardware claim.

The question is not whether KKA is disruptive in general. The testable question is:

> For each actual VRT attention pathway, which mathematical operations are candidates for replacement by the EIS KKA operator, which operations must remain or be supplied by companion logic, and what output-fidelity evidence is required before substitution can be accepted?

The KKA architectural rule under evaluation is **NO_EXPLICIT_SOFTMAX_IN_KKA_PATH**. This is a structural requirement for a KKA candidate. It is not a claim that KKA is mathematically identical to classical SoftMax attention.

All claims in this document are tagged:
- **SOURCE_CODE_VERIFIED** — directly visible in the pinned upstream source.
- **DERIVED** — follows from the pinned model configuration and source structure.
- **ASSUMED** — a proposed EIS architectural hypothesis.
- **UNKNOWN** — requires runtime capture, formal derivation, experiment, or measurement.

No runtime activation, output-quality, latency, energy, or physical-device result is claimed here.

## 2. Source-grounded VRT attention structure

The pinned `models/network_vrt.py` implements `WindowAttention`, `TMSA`, `TMSAG`, and `RTMSA`.

### 2.1 WindowAttention self-attention path

**SOURCE_CODE_VERIFIED**
1. Input features are projected by `qkv_self` into Q, K, and V.
2. The self-attention path computes scaled dot products: `(q * scale) @ k.transpose(-2, -1)`.
3. When `relative_position_encoding=True`, learned relative-position bias is added to the logits.
4. If a shifted-window mask is supplied, it is added to the logits after reshaping by window count.
5. `self.softmax` is applied to the resulting logits.
6. The probabilities are multiplied by V.
7. The resulting attention output is reshaped and passed through `self.proj`.

### 2.2 Mutual-attention path in TMSA

**SOURCE_CODE_VERIFIED**
1. When `mut_attn=True`, the module constructs a separate `qkv_mut` projection from `x + position_bias.repeat(1, 2, 1)`.
2. The projected Q, K, and V tensors are each split into two token halves.
3. Two cross-half attention calls are made: `attention(q2, k1, v1, ...)` and `attention(q1, k2, v2, ...)`.
4. These mutual-attention calls set `relative_position_encoding=False`; the sine position encoding is introduced before `qkv_mut`.
5. Each mutual-attention call still invokes the same `attention` method and therefore still applies SoftMax.
6. The two mutual outputs are concatenated with the self-attention output, then passed through the shared `self.proj`.

**Important:** TMSA is not just one QK → SoftMax → AV path. In mutual-attention blocks it contains one self-attention call plus two cross-half mutual-attention calls, followed by concatenation and projection. The trace must retain pathway identity and call order.

### 2.3 TMSA versus RTMSA

**SOURCE_CODE_VERIFIED**
- VRT stages 1–7 construct TMSA groups with a mutual-attention portion and a self-attention-only portion. The mutual portion uses `mut_attn=True`; the self-only portion uses `mut_attn=False`.
- The stage-8 `RTMSA` residual group is constructed with `mut_attn=False`. It therefore uses self-attention only.
- In the supplied model configuration, stages 1–7 use 120-dimensional embeddings and six heads. Stage 8 uses 180-dimensional embeddings and six heads.
- The supplied model configuration uses `window_size=[6,8,8]`; the mutual-attention portion of stages 1–7 is constructed with temporal window length 2, while the stage's self-attention portion uses the configured temporal window length 6.
- Stage-8 independent reconstruction blocks at indices 11 and 12 use temporal window length 1; other stage-8 blocks use the configured temporal window.

These distinctions matter: the 120-channel / six-head description identifies the early-stage configuration, not every attention block in the complete VRT model.

## 3. Operator-boundary disposition

| Operator / data path | Pinned VRT behavior | KKA audit disposition |
|---|---|---|
| Input normalization and window partition | LayerNorm, padding, cyclic shift, partition into windows | **RETAIN / COMPANION.** Not eliminated by the no-SoftMax rule. |
| `qkv_self` | Learned linear projection produces Q, K, V | **RETAIN OR REDESIGN.** A KKA substitution does not inherently remove learned projections. |
| `qkv_mut` and sine position encoding | Separate learned projection after adding sine positional encoding; Q/K/V split into halves | **RETAIN / REDESIGN / UNKNOWN.** Must preserve the mutual pathway's positional and cross-half semantics if that pathway is targeted. |
| `qk_raw` | Scaled QK transpose product | **KKA CANDIDATE.** Must define the KKA interaction quantity and its scaling/normalization contract. |
| Relative-position bias | Learned bias added on the self-attention path | **COMPANION / UNKNOWN.** Define how the bias is represented and applied without silently changing the score function. |
| Shifted-window mask | Additive mask applied before SoftMax when supplied | **COMPANION / REQUIRED SEMANTICS.** The candidate must preserve exclusion of masked token pairs. |
| `attn_probs_softmax` | Explicit SoftMax on self and mutual attention calls | **ABSENT IN KKA PATH BY RULE.** No electronic SoftMax may be reintroduced inside the claimed KKA attention path. This does not establish output equivalence. |
| `attn_weighted_v` | SoftMax probabilities multiplied by V | **KKA CANDIDATE / UNKNOWN.** Define the replacement output mathematically. It may not be assumed to equal classical probability-weighted V. |
| Mutual-output concatenation | Two cross-half outputs concatenated with self-attention output | **RETAIN / COMPANION.** Preserve ordering, dimensions, and pathway semantics. |
| `WindowAttention.proj` | Shared learned linear projection after attention output assembly | **RETAIN / REDESIGN.** The existing G1 trace does not independently record this projection's input and output. |
| Residual, MLP/GEGLU, LayerNorm, window merge/reverse shift | Surround attention blocks | **OUTSIDE THE NARROW KKA CLAIM.** Profile separately; do not count them as eliminated. |

## 4. G1 trace coverage and known instrumentation gap

The current `scripts/video_g1/trace_vrt_g1.py` instruments modules exposing `qkv_self` and `attention`, captures Q/K/V and attention intermediates, and returns the original upstream attention result.

**SOURCE_CODE_VERIFIED**
- It records Q, K, V; scaled raw QK; logits after relative bias and mask; SoftMax probabilities; weighted-V output; and diagnostic-versus-upstream maximum absolute difference.
- It currently does not separately record the `qkv_self` / `qkv_mut` projection outputs or the input/output of `WindowAttention.proj`.
- Its current record fields do not explicitly label calls as self-attention versus mutual cross-half attention. The module name and call index alone are insufficient as a stable semantic label.
- It records every instrumented `WindowAttention` module encountered during the forward pass, not just the 120-dimensional early-stage blocks.
- It is a single-crop diagnostic, not the 400-frame REDS4 benchmark or an energy/latency measurement.

**Required G1.1 trace extension (no model behavior change):**
1. Add stable module identity and stage/block identity where recoverable.
2. Label each attention call as `self`, `mutual_cross_half_1`, or `mutual_cross_half_2`; record call order and token count.
3. Record `qkv_self` and `qkv_mut` projection output summaries, with explicit split boundaries for mutual Q/K/V.
4. Record `WindowAttention.proj` input and output summaries.
5. Record whether relative-position encoding and mask are active for each call.
6. Retain the current original-output return path and diagnostic-vs-upstream comparison.
7. Include an explicit trace schema version and pinned model/configuration digest.

Do not run this trace until REDS4/checkpoint artifact custody and the VRT/SpyNet commercial-rights gate are resolved, and an authorized GPU/runtime is available. CPU-only tracing may be used only as a functional diagnostic and must not be called a performance baseline.

## 5. KKA operator acceptance contract

The evaluator returns exactly one of `ACCEPT`, `REJECT`, or `INCONCLUSIVE`.

### REJECT conditions
- An explicit SoftMax is present inside the claimed KKA attention path.
- A masked token pair contributes when the reference semantics require it to be excluded.
- A required self/mutual pathway, positional term, output dimension, or residual contract is silently dropped.
- The candidate claims exact SoftMax equivalence without a proof covering the stated input domain and numerical assumptions.

### INCONCLUSIVE conditions
- Required VRT runtime tensors or stage/call identities are unavailable.
- The KKA replacement function or its scaling/normalization contract is not specified.
- Mask or positional-bias handling is unspecified.
- The only evidence is a paper, patent, simulation proposal, solver success, or source-code inspection.
- Output fidelity, numerical stability, or complete system energy boundary has not been evaluated.

### ACCEPT conditions
All must hold:
1. The KKA path contains no explicit SoftMax.
2. A complete mathematical operator contract specifies inputs, outputs, scaling, mask semantics, positional terms, and numerical domain.
3. The candidate is compared against the pinned electronic VRT baseline using identical inputs and a declared evaluation protocol.
4. The task-level 4× REDS4 evaluation reports PSNR, SSIM, and LPIPS separately, with sequence-level and aggregate results and uncertainty/variation.
5. Any architectural retraining or fine-tuning is disclosed; do not compare a changed model as if it were a drop-in operator replacement.
6. Latency and energy are measured over a complete, explicitly bounded system, including optical source, modulation, tuning, coupling, detector/TIA, ADC/DAC where used, control, calibration, memory/data movement, and electronic companion operations.
7. No unmeasured component is treated as zero.

Passing this operator audit is not physical qualification. Hardware selection and device qualification remain separate gates.

## 6. Evidence labels and current status

| Claim | Status |
|---|---|
| VRT contains explicit SoftMax in its self-attention and mutual-attention calls | **SOURCE_CODE_VERIFIED** |
| TMSA mutual-attention blocks execute two cross-half attention calls in addition to self-attention | **SOURCE_CODE_VERIFIED** |
| Stage-8 RTMSA uses self-attention only | **SOURCE_CODE_VERIFIED** |
| KKA can replace the SoftMax attention operator while preserving useful VRT restoration quality | **ASSUMED / UNKNOWN** |
| KKA is mathematically equivalent to classical SoftMax attention | **UNKNOWN; NOT CLAIMED** |
| KKA reduces end-to-end VRT energy or latency | **UNKNOWN; NOT CLAIMED** |
| KKA improves PSNR, SSIM, or LPIPS on REDS4 | **UNKNOWN; NOT CLAIMED** |
| A particular MZI, MRR, SOA, or hybrid embodiment is selected | **NOT SELECTED** |

Current REDS4 status remains `INCONCLUSIVE`: no authorized runtime trace, complete dataset/checkpoint hash custody, full 400-frame baseline, quality result, or energy measurement is asserted by this document.

## 7. Immediate next actions

1. Resolve VRT and auxiliary SpyNet checkpoint commercial-use rights before acquiring or executing the artifacts in EIS commercial R&D.
2. Extend the trace instrumentation as specified in Section 4; validate it with synthetic fixtures and source-level tests before any runtime.
3. Once rights and runtime authorization are clear, capture the G1 electronic trace with the pinned code, checkpoint, dataset, configuration, and environment hashes.
4. Build a KKA candidate operator specification that explicitly handles self-attention and mutual cross-half attention, masks, positional information, and value aggregation without SoftMax.
5. Run an offline numerical comparison on captured tensors before any full VSR quality benchmark.
6. Only after tensor-level tests pass, run the authorized full REDS4 quality comparison and separately meter complete-system energy.

No paid simulation, cloud GPU spend, dataset purchase, hardware selection, PR merge, or physical qualification is authorized by this contract.
