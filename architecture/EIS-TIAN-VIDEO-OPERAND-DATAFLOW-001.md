# EIS-TIAN-VIDEO-OPERAND-DATAFLOW-001

**Status:** Source-grounded operand/dataflow specification; provisional.  
**Date:** 2026-12-14  
**Track:** Video workload / operand mapping; separate from Lean proof repair.  
**Branch:** `arch/eis-tian-video-operand-dataflow-001`  
**Decision:** No A/B assignment, photonic architecture, or paid simulation is selected or authorized.

## 1. Purpose

Make the computation visible before attempting to map it onto Tian's dynamic A/B optical-interference interface.

The first reference workload is four-times video super-resolution (VSR) using the official VRT REDS six-frame model configuration and REDS4 evaluation protocol. The first candidate block for detailed tracing is the **first mutual-attention TMSA block in VRT Stage 1**.

This document separates:

1. **SOURCE_REPORTED** — facts stated by the pinned VRT implementation or the cited Tian paper.
2. **DERIVED** — direct consequences of those source facts, with derivation stated.
3. **ASSUMED** — a proposed EIS interpretation or candidate mapping.
4. **UNKNOWN** — values or mappings not recovered or measured.

A model tensor is not automatically an optical signal. A tensor dimension is not automatically a Tian path. The document does not claim that Tian demonstrated VSR or that VRT maps directly onto Tian's chip.

## 2. Pinned reference workload

### 2.1 VRT source identity

- Repository: https://github.com/JingyunLiang/VRT
- Source revision inspected: `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`
- Main testing entry point: [main_test_vrt.py at pinned revision](https://github.com/JingyunLiang/VRT/blob/ed9498a9de21d80cde744b9ab5d3986e1a3bac83/main_test_vrt.py)
- Model implementation: [models/network_vrt.py at pinned revision](https://github.com/JingyunLiang/VRT/blob/ed9498a9de21d80cde744b9ab5d3986e1a3bac83/models/network_vrt.py)
- Dataset/test protocol and task command: [README.md at pinned revision](https://github.com/JingyunLiang/VRT/blob/ed9498a9de21d80cde744b9ab5d3986e1a3bac83/README.md)
- Paper: Liang et al., *VRT: A Video Restoration Transformer*, arXiv:2201.12288 (2022), https://arxiv.org/abs/2201.12288

The repository's README identifies the implementation as the official PyTorch implementation and documents video SR on REDS, including the REDS4 test split.

### 2.2 Selected task configuration

The VRT task identifier is:

`001_VRT_videosr_bi_REDS_6frames`

The pinned `prepare_model_dataset` configuration in `main_test_vrt.py` specifies:

| Parameter | Source value | Evidence |
|---|---:|---|
| Upscale factor | 4 | SOURCE_REPORTED |
| Model image size | [6, 64, 64] | SOURCE_REPORTED |
| Base window size | [6, 8, 8] | SOURCE_REPORTED |
| Stage depths | [8,8,8,8,8,8,8,4,4,4,4,4,4] | SOURCE_REPORTED |
| Embedding dimensions | seven stages at 120, then six at 180 | SOURCE_REPORTED |
| Attention heads | 6 at each stage | SOURCE_REPORTED |
| Parallel-warping frames (`pa_frames`) | 2 | SOURCE_REPORTED |
| Deformable groups | 12 | SOURCE_REPORTED |
| Independent reconstruction stages | [11,12] | SOURCE_REPORTED |

**Important interpretation:** “6 frames” in the task name and base model/window configuration does not mean REDS4 contains only six frames or that every inference call is exactly a six-frame clip. The README identifies REDS4 as four videos and 400 frames in total. The testing code loads video sequences and can process them in temporal tiles. Six is the configured temporal attention-window dimension for relevant VRT blocks.

### 2.3 Documented evaluation command

The README documents this command for task 001:

```bash
python main_test_vrt.py \
  --task 001_VRT_videosr_bi_REDS_6frames \
  --folder_lq testsets/REDS4/sharp_bicubic \
  --folder_gt testsets/REDS4/GT \
  --tile 40 128 128 \
  --tile_overlap 2 20 20
```

The README identifies REDS4 as four test videos (IDs 000, 011, 015, 020), 400 frames total. The command uses low-quality bicubic x4 input and the corresponding ground-truth directory.

The three tile dimensions are temporal, height, and width. The documented temporal tile is 40 frames with overlap 2; the spatial tile is 128 by 128 with overlap 20. This is a testing/memory strategy, not the TMSA attention window. The model's local temporal attention window is configured separately.

The pinned testing script reports per-video and average PSNR, SSIM, PSNR_Y, and SSIM_Y. LPIPS is **not** computed by this script. If EIS adds LPIPS, it must be a separate, pinned evaluation procedure.

No EIS baseline execution has yet been performed. Dataset file checksums, downloaded checkpoint checksum, dependency lock, GPU/runtime identity, and actual baseline metrics remain UNKNOWN.

## 3. Actual model dataflow leading to the selected block

The VRT implementation shows that the selected TMSA block does not receive raw video pixels directly.

### 3.1 Input and alignment path

The VRT forward path accepts input with shape:

`(N, D, C, H, W)`

where the dimensions are batch, temporal frames, channels, height, and width.

For the VSR configuration with parallel warping enabled, the forward path:

1. Retains a low-quality input copy for the final residual.
2. Computes backward and forward optical flows using SpyNet.
3. Builds aligned neighboring-frame image features using flow warping.
4. Concatenates the original, backward-aligned, and forward-aligned image channels.
5. Applies the first 3D convolution (`conv_first`) to create feature channels.
6. Passes the feature tensor through the multistage VRT body.

Thus, the first Stage 1 attention block consumes **learned feature values after alignment and convolution**, not RGB samples directly. The SpyNet flow estimation, image warping, convolution, and concatenation costs are part of the complete workload even if they are not assigned to the photonic candidate.

### 3.2 Stage 1 structure

The selected task config supplies Stage 1 with:

- feature dimension: 120;
- attention heads: 6;
- Stage 1 depth: 8 TMSA blocks;
- mutual-attention ratio: default 0.75;
- parallel warping: 2 frames.

The `Stage` implementation creates two attention groups:

**Group 1 — mutual and self attention**
- Depth: `int(8 × 0.75) = 6` TMSA blocks.
- Window: `(2, 8, 8)`.
- Mutual attention enabled.
- Followed by a learned linear projection and residual addition.

**Group 2 — self attention only**
- Remaining depth: 2 TMSA blocks.
- Window: `(6, 8, 8)`.
- Mutual attention disabled.
- Followed by a learned linear projection and residual addition.

The first block selected for this artifact is the first TMSA block in Group 1. Its mutual-attention window contains:

[
2 	imes 8 	imes 8 = 128
]

tokens per window. This is a source-derived count, not an optical path count.

The separate self-attention group uses the six-frame window:

[
6 	imes 8 	imes 8 = 384
]

tokens per window.

### 3.3 Operations inside the selected TMSA block

The pinned `TMSA` and `WindowAttention` implementations establish this high-level sequence:

1. Layer normalization.
2. Pad and (for shifted blocks) cyclically shift the feature volume.
3. Partition into spatiotemporal windows.
4. Compute self-attention Q/K/V through `qkv_self`.
5. Compute mutual-attention Q/K/V through `qkv_mut`, with positional encoding.
6. For mutual attention, split the token sequence into two halves and form cross-half attention paths:
   - (q_2) with (k_1,v_1);
   - (q_1) with (k_2,v_2).
7. Compute attention logits using scaled query-key products.
8. Add relative-position bias for self-attention and apply any shifted-window mask.
9. Apply softmax.
10. Multiply attention weights by values.
11. Concatenate the mutual- and self-attention results where enabled, then apply the output projection.
12. Merge windows, reverse shifts, and apply the attention residual path.
13. Apply a second LayerNorm and GEGLU feed-forward path:
    - two learned linear transforms;
    - GELU on one branch;
    - elementwise gate/product;
    - dropout;
    - output linear transform;
    - residual addition.

The implementation therefore contains multiple distinct computational operations. The Tian interference operation cannot be assumed to replace the entire TMSA block.

## 4. Candidate tensor-to-operand schedule

### 4.1 Tian-side facts to preserve

The cited Tian PTC reference describes dynamically modulated optical operands:

- (A_i(t)): independently modulated A-side fields on separate paths;
- (B(t)): a dynamically modulated B-side field broadcast to the interaction paths;
- optical interference followed by balanced photodetection;
- amplitude–phase coupling associated with MZI modulation.

For EIS bookkeeping, preserve the detector cross-term convention:

[
Y_i propto int operatorname{Re}!left(A_i(t)B_i^*(t)ight),dt
]

This is a conceptual cross-term expression. Exact scale factors, integration interval, detector normalization, modulation encoding, and any additional terms must be recovered from the paper's equations and device details before quantitative use. Do not replace the real cross-term with an imaginary cross-term.

Reference: Tian et al., *PhotoniX* 6, 45 (2025), DOI: https://doi.org/10.1186/s43074-025-00182-7

### 4.2 Candidate mapping for the first mutual-attention block

The first candidate optical sub-operation is the query-key interaction used to form attention logits. For a head (h), query token (a), key token (b), and head-channel coordinate (r), the software attention logit has the form:

[
L_{h,a,b} =
rac{1}{sqrt{d_h}}
sum_{r=1}^{d_h} Q_{h,a,r}K_{h,b,r}
]

For Stage 1, the configured embedding dimension is 120 and there are 6 heads, so:

[
d_h = 120/6 = 20
]

This equation describes the software operation. It is not yet an EIS optical encoding.

**Candidate operand hypothesis (ASSUMED):**

- A-side candidate: one operand component from a query vector (Q_{h,a,:}), distributed over available independently modulated A paths and/or time slots.
- B-side candidate: the corresponding key-vector component (K_{h,b,:}), dynamically presented on the broadcast B stream.
- Detected cross-products would need to be accumulated over the 20 head-channel coordinates to produce each query-key dot product.
- The same schedule must separately account for both mutual-attention directions and the self-attention operation.

This is only a candidate. No mapping of token, head, channel, or pair indices to physical paths, time slots, wavelengths, or detectors has been selected.

### 4.3 The second attention product is a separate operation

After softmax, VRT computes attention-weighted value aggregation:

[
O_{h,a,:} =
sum_b operatorname{Softmax}(L)_{h,a,b}V_{h,b,:}
]

This creates a second possible operand pairing:

- one operand: attention coefficients;
- other operand: value-vector components.

It requires its own schedule, accumulation, and data movement analysis. It must not be conflated with the query-key logit calculation.

### 4.4 Why the mapping is not direct

The selected VRT mutual-attention window has 128 tokens and 20 channel components per head; the self-attention window has 384 tokens. Tian's cited 10×1 reference has ten A paths and a shared B operand. These are different index spaces.

It is therefore invalid to declare:
- one VRT token = one optical path;
- one attention head = one optical path;
- one video frame = one optical time slot;
- 20 head channels = 10 A paths without a specified serialization/accumulation scheme.

A valid schedule must explicitly state how the query index, key index, head index, channel-reduction index, direction, and successive windows are serialized or parallelized. It must also include the cost of loading and buffering intermediate Q/K/V and attention values.

## 5. Operand schedule template

The following is the required schedule schema. Entries remain UNKNOWN until derived from an instrumented reference execution and an explicit candidate mapping.

| Schedule dimension | Required value | Current status |
|---|---|---|
| Model stage/block identifier | Stage 1 / Group 1 / TMSA block 0 | SOURCE_REPORTED |
| Feature tensor layout | Exact runtime shape and layout at block input | UNKNOWN |
| Window identity | Temporal/spatial window indices and boundary handling | SOURCE_REPORTED / runtime confirmation pending |
| Attention direction | Self, mutual direction 1, mutual direction 2 | SOURCE_REPORTED |
| Head index | (h in [0,6)) | DERIVED |
| Query token index | (a) in the 128-token mutual window | DERIVED |
| Key token index | (b) in the 128-token mutual window | DERIVED |
| Head-channel reduction | (r in [0,20)) | DERIVED |
| A-side payload | Exact encoded scalar/vector and its index tuple | UNKNOWN |
| B-side payload | Exact encoded scalar/vector and its index tuple | UNKNOWN |
| A path assignment | (i mapsto) tensor index / time slot | UNKNOWN |
| B broadcast reuse | Which query/key/head/channel operations reuse a B symbol | UNKNOWN |
| Modulation representation | Mapping from signed numeric value to optical amplitude/phase | UNKNOWN |
| Synchronization | Symbol clock, skew tolerance, launch/settle schedule | UNKNOWN |
| Detection and accumulation | Detector output scaling, integration, reduction order | UNKNOWN |
| Output identity | Exact tensor element(s) produced by a detection/accumulation group | UNKNOWN |
| Reconfiguration cadence | Per symbol, channel, pair, window, or frame | UNKNOWN |
| Buffer lifetime | Q/K/V/logits/softmax/output storage and reuse | UNKNOWN |

No numerical modulation rate, optical power, phase-shifter energy, or throughput is inferred from the model tensor dimensions.

## 6. Complete-system ledger

Every entry below must be accounted for under one fixed system boundary. Missing values remain UNKNOWN.

| Stage | Work | Required accounting | Evidence |
|---|---|---|---|
| Decode/input | REDS4 low-resolution frame input | bytes, format, host/device transfer, preprocessing | UNKNOWN |
| Flow estimation | SpyNet forward/backward flow | operations, memory traffic, latency, energy | SOURCE_REPORTED graph; cost UNKNOWN |
| Image alignment | Flow warp and concatenation | interpolation, padding, memory traffic, latency, energy | SOURCE_REPORTED graph; cost UNKNOWN |
| Feature stem | 3D convolution | MACs, activation traffic, latency, energy | SOURCE_REPORTED graph; cost UNKNOWN |
| TMSA normalization/partition | LayerNorm, pad, shift, window partition | memory movement, normalization cost, latency | SOURCE_REPORTED graph; cost UNKNOWN |
| Q/K/V projection | `qkv_self`, `qkv_mut` | parameter reads, activation reads/writes, projection cost | SOURCE_REPORTED graph; cost UNKNOWN |
| Query-key interaction | scaled dot products | optical/electronic operations, accumulation, precision/error | SOURCE_REPORTED graph; candidate optical mapping ASSUMED |
| Bias/mask/softmax | relative bias, mask, softmax | arithmetic, buffering, nonlinear precision, latency | SOURCE_REPORTED graph; cost UNKNOWN |
| Attention-value product | attention weights times V and reduction | operations, buffering, conversion and accumulation | SOURCE_REPORTED graph; candidate mapping ASSUMED |
| Output projection | attention projection | matrix operation and memory traffic | SOURCE_REPORTED graph; cost UNKNOWN |
| GEGLU/residual | LayerNorm, linear layers, GELU, gate product, residual | arithmetic, activation traffic, precision and energy | SOURCE_REPORTED graph; cost UNKNOWN |
| Parallel feature warping | flow-guided deformable alignment and fusion | flow/offset/mask, warping, deformable convolution, buffering | SOURCE_REPORTED graph; cost UNKNOWN |
| Optical source/interface | laser, splitting, coupling, modulators and drivers | optical power, insertion loss, DAC/driver energy, thermal tuning | UNKNOWN |
| Detection/readout | BPD, TIA, ADC and digital accumulation | noise, bandwidth, ENOB, energy, latency | UNKNOWN |
| Reconstruction | upsampling and output convolutions | compute, memory, latency and energy | SOURCE_REPORTED graph; cost UNKNOWN |
| Output/metrics | restored frames and reference comparison | PSNR, SSIM, PSNR_Y, SSIM_Y; optional separately specified LPIPS | SOURCE_REPORTED protocol; EIS results UNKNOWN |
| Full system | all required components | joules/video, joules/frame, latency/frame, throughput, quality | UNKNOWN |

The optical source and interface budget must include the actual drive/control work required to produce the dynamic A/B operands. Passive interference does not make the full optical/electronic path energy-free.

## 7. Evidence and provenance register

| Item | Evidence class | Notes |
|---|---|---|
| VRT task configuration and model dimensions | SOURCE_REPORTED | Pinned official source revision |
| REDS4 test split and test command | SOURCE_REPORTED | Pinned VRT README |
| VRT TMSA operations and tensor transformations | SOURCE_REPORTED | Pinned `network_vrt.py` |
| VRT runtime tensor shapes for a selected sample | UNKNOWN | Requires instrumented execution |
| Exact downloaded checkpoint SHA-256 | UNKNOWN | Must pin release asset and hash |
| Exact dataset file hashes | UNKNOWN | Must produce manifest |
| Tian A/B dynamic operand behavior | SOURCE_REPORTED | Tian paper; exact EIS mapping not implied |
| VRT-to-Tian A/B operand assignment | ASSUMED | Candidate only |
| VRT/Tian optical numerical equivalence | UNKNOWN | Must derive and test |
| Optical amplitude/phase encoding range and calibration | UNKNOWN | Requires source recovery and device specification |
| EIS optical noise, loss, ENOB, energy, throughput | UNKNOWN | No EIS measurement |
| Task-level photonic/hybrid quality and energy | UNKNOWN | No simulation or measurement |
| Physical qualification | UNKNOWN | Not claimed |

## 8. Next engineering gate: instrument the electronic reference

Before any photonic simulation, establish a reproducible software trace for the selected block.

1. Pin the VRT source commit, release checkpoint asset, checkpoint SHA-256, Python/PyTorch/CUDA versions, and dataset manifest with file hashes.
2. Reproduce the documented REDS4 test protocol and save per-video PSNR/SSIM/PSNR_Y/SSIM_Y. Record hardware, precision, tile settings, and runtime.
3. Add non-invasive instrumentation at the first Stage 1 mutual-attention TMSA block:
   - capture input tensor shape and layout;
   - capture window count and token ordering;
   - capture Q/K/V tensor shapes for both self and mutual attention;
   - capture logits before/after bias and mask;
   - capture softmax output and attention-value output;
   - capture output projection and GEGLU/residual tensors;
   - record operator time, memory allocation/traffic where available, and execution precision.
4. Verify the captured values against the uninstrumented reference path within a declared numerical tolerance.
5. Produce a deterministic operand trace with explicit tuple indices ((stage, block, direction, window, head, query, key, channel)).
6. Only then propose a concrete A/B serialization and accumulation schedule. Compare it against the electronic implementation at identical numerical inputs and outputs.

This gate is a software/model characterization task. It does not require Tidy3D, PhotonForge, paid simulation, a new PIC layout, or a Lean architecture theorem.

## 9. Decision record

- Workload anchor: VRT four-times video SR, REDS-trained six-frame configuration, REDS4 test protocol — **candidate selected for characterization**, not yet EIS baseline-qualified.
- First block: Stage 1, Group 1, first mutual-attention TMSA block — **selected for tracing**.
- A/B assignment: **not selected**.
- F1–F6 architecture: **not selected**.
- Tian optical encoding/calibration parameters: **not recovered here**.
- Paid simulation: **not authorized**.
- Physical qualification or photonic advantage: **not claimed**.

## 10. Primary source links

1. VRT official README, pinned commit: https://github.com/JingyunLiang/VRT/blob/ed9498a9de21d80cde744b9ab5d3986e1a3bac83/README.md
2. VRT test entry point, pinned commit: https://github.com/JingyunLiang/VRT/blob/ed9498a9de21d80cde744b9ab5d3986e1a3bac83/main_test_vrt.py
3. VRT model implementation, pinned commit: https://github.com/JingyunLiang/VRT/blob/ed9498a9de21d80cde744b9ab5d3986e1a3bac83/models/network_vrt.py
4. Liang et al., VRT paper: https://arxiv.org/abs/2201.12288
5. Tian et al., PhotoniX 6, 45 (2025): https://doi.org/10.1186/s43074-025-00182-7
