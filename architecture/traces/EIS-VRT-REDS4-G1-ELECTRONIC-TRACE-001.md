# EIS-VRT-REDS4-G1-ELECTRONIC-TRACE-001

**Status:** G1 source-level operator trace completed; runtime activation capture and benchmark execution pending.  
**Date:** 2026-12-14  
**EIS track:** `arch/eis-video-spatiotemporal-photonic-operator-001`  
**Workload:** Video super-resolution ×4, VRT task 001, REDS4.

## 1. Frozen candidate and provenance

- Official implementation: https://github.com/JingyunLiang/VRT
- Pinned upstream commit: `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`.
- `README.md` blob: `49a569ee7a2a7cb7d7d47ba830549fa4e57fa77f`.
- `main_test_vrt.py` blob: `ebf7d8699ddd9aa5b7a93dd98f8ea36d28b8b19d`.
- `models/network_vrt.py` blob: `18280b6a6e69c56632dc147b19ecac7f4a02fb30`.
- `data/dataset_video_test.py` blob: `c8c11aa1359d915466d9927a60cae46a0052432b`.

The official README identifies `001_VRT_videosr_bi_REDS_6frames` as video SR trained on REDS with a six-frame configuration and tested on REDS4. REDS4 contains four sequences (`000`, `011`, `015`, `020`), 400 frames total. The task is bicubic-downsampled ×4 video SR.

Official command:

```bash
python main_test_vrt.py \
  --task 001_VRT_videosr_bi_REDS_6frames \
  --folder_lq testsets/REDS4/sharp_bicubic \
  --folder_gt testsets/REDS4/GT \
  --tile 40 128 128 \
  --tile_overlap 2 20 20
```

**Temporal clarification:** “6frames” is the model/task configuration and its temporal attention window. The official test command uses a temporal test tile of 40 frames with overlap 2. It does not call the model once per six-frame input. Training/window context, inference clip length, and optical/electrical symbol time are separate dimensions.

### Checkpoint and sample identity

- Checkpoint: `model_zoo/vrt/001_VRT_videosr_bi_REDS_6frames.pth`.
- Download source: VRT GitHub release tag `v0.0`.
- Checkpoint SHA-256: **UNKNOWN; compute at runtime**.
- Dataset archive/version and per-frame SHA-256: **UNKNOWN; record at runtime**.
- Deterministic diagnostic sample proposal: sequence `000`, first six lexicographically sorted LQ frames, top-left 64×64 crop. Record exact filenames and hashes when materialized.
- The 64×64 crop is for operator tracing only, not the full-sequence quality benchmark.

No measured PSNR/SSIM is claimed.

## 2. Exact task configuration

Upstream `main_test_vrt.py::prepare_model_dataset()` defines task 001 as:

| Parameter | Value | Provenance |
|---|---:|---|
| Upscale | 4 | SOURCE_REPORTED |
| `img_size` | [6,64,64] | SOURCE_REPORTED |
| `window_size` | [6,8,8] | SOURCE_REPORTED |
| `depths` | [8,8,8,8,8,8,8,4,4,4,4,4,4] | SOURCE_REPORTED |
| `indep_reconsts` | [11,12] | SOURCE_REPORTED |
| `embed_dims` | seven 120s, then six 180s | SOURCE_REPORTED |
| `num_heads` | thirteen entries, all 6 | SOURCE_REPORTED |
| `pa_frames` | 2 | SOURCE_REPORTED |
| `deformable_groups` | 12 | SOURCE_REPORTED |

Checkpoint loading is strict (`strict=True`). The upstream script downloads the checkpoint from release `v0.0` if absent.

**Critical correction:** task 001 sets `pa_frames=2`, not 6. This controls the flow-guided parallel-alignment path and is distinct from the six-frame model/window configuration. The flow path estimates adjacent-frame forward/backward flow and warps neighboring features. Do not infer six PA paths or six optical paths from the task name.

## 3. Chosen operator block

**Primary target:** Stage 1, first Temporal Mutual Self Attention block:

`model.stage1.residual_group1.blocks[0]`

Its attention module is `WindowAttention(mut_attn=True)`. This is a real temporal mutual-attention computation with two directional cross-group Q/K/V interactions, a separate self-attention path, softmax, and value aggregation. It is a useful first candidate for testing whether a KKA-style two-dynamic-operand interference primitive could replace or approximate part of the electronic operation. It is not assumed equivalent to KKA.

**Companion context block:** Stage 1, first block of the self-attention-only residual group:

`model.stage1.residual_group2.blocks[0]`

This block uses a six-frame temporal window and provides a distinct six-frame spatiotemporal self-attention trace.

## 4. Source-derived tensor and operator trace

### Stage 1 feature tensor

For a diagnostic six-frame, 64×64 crop:

- Input clip: `[B,D,C,H,W] = [1,6,3,64,64]`.
- VRT first computes adjacent-frame flow and flow-guided warped inputs.
- Original RGB plus backward/forward four-neighbor warped features are concatenated before `conv_first`.
- `conv_first` is a 3D convolution with kernel `(1,3,3)`, producing 120 feature channels.
- Stage 1 keeps the spatial/temporal resolution (`reshape='none'`).

The first Stage 1 TMSA therefore receives feature coordinates equivalent to `[B,D,H,W,C] = [1,6,64,64,120]` before window partitioning. These are source-derived shapes for the specified crop, not measured activation records; runtime capture must confirm them.

### Primary mutual-attention block

Stage 1 has depth 8 and `mul_attn_ratio=0.75`:
- mutual+self-attention group depth: `int(8×0.75)=6`;
- self-only group depth: 2.

The first group uses temporal window `(2,8,8)`; its first block has zero shift. For a 6×64×64 feature volume:

- windows: `(6/2) × (64/8) × (64/8) = 192`;
- tokens per window: `2×8×8 = 128`;
- embedding width: 120;
- heads: 6;
- per-head width: 20.

The attention module computes:

1. **Self branch:** learned `qkv_self` projection from each 128-token window.
   - Q/K/V shape: `[192,6,128,20]`.
   - scaled dot-product score shape: `[192,6,128,128]`.
   - learned relative-position bias is added; softmax is applied over the last axis; attention weights multiply V.

2. **Mutual branch:** separate learned `qkv_mut` projection after adding sine spatial position encoding.
   - split the 128-token sequence into two 64-token groups;
   - compute directional cross-attention `Q2 K1ᵀ` and `Q1 K2ᵀ`;
   - each score tensor shape: `[192,6,64,64]`;
   - softmax and corresponding V aggregation are applied to both directions;
   - the two aligned outputs are concatenated.

3. **Projection:** mutual output `[192,128,120]` is concatenated with self output `[192,128,120]` along features, yielding `[192,128,240]`, then projected back to 120 channels.

4. **Block remainder:** residual addition and GEGLU feed-forward module (hidden width 240) follow attention.

Q/K/V are runtime activations. Projection weights, relative-position bias, and learned linear parameters are model parameters, not runtime operands. Mutual and self branches have separate learned QKV projections.

### Six-frame self-attention companion

The first self-only block in `residual_group2` uses `window_size=(6,8,8)`:

- windows: `(6/6) × (64/8) × (64/8) = 64`;
- tokens per window: `6×8×8 = 384`;
- embedding width 120; 6 heads; head width 20;
- Q/K/V shape: `[64,6,384,20]`;
- score tensor shape: `[64,6,384,384]`;
- scaled QKᵀ, relative-position bias, softmax, then attention-weighted V.

This is where the configured six-frame temporal window is explicit in Stage 1 self-attention. It is not six independent optical channels.

## 5. Operator graph and operand classification

| Operator | Dynamic inputs | Static/model inputs | Output | Candidate status |
|---|---|---|---|---|
| `qkv_self(x)` | Stage 1 features | Learned projection weights/bias | Q,K,V | Linear projection; not automatically photonic |
| Self `QKᵀ` | Q and K activations | Scale; relative-position bias | Logits | Candidate bilinear primitive |
| `qkv_mut(x+pos)` | Stage 1 features | Learned weights; positional encoding | Q,K,V | Linear projection |
| `Q2K1ᵀ`, `Q1K2ᵀ` | Two dynamic Q/K groups | Scale | Cross-group logits | Strongest first two-dynamic-operand candidate |
| Softmax | Runtime logits | Mask/axis semantics | Normalized weights | Not assumed equivalent to KKA |
| Attention weights × V | Runtime weights and V | Tensor layout | Aggregated features | Third dynamic operand path; account separately |
| Output projection | Concatenated runtime features | Learned weights | 120-channel features | Linear layer |
| GEGLU MLP | Runtime features | Learned weights/bias | Updated features | Retain in electronic baseline initially |

**A/B assignment remains unresolved.** Q and K are plausible operands for the score calculation, but that does not implement the complete attention block. Softmax replacement/approximation and subsequent value aggregation by V are separate operations. A/B must not be assigned to RGB frames, frame indices, or physical paths by assumption.

The KKA interference primitive is not, by definition, the same operation as ordinary softmax attention. Any mapping needs an equation-level transformation, output scaling, normalization, positional-bias handling, masking semantics, and numerical/task-quality analysis.

## 6. Operations outside the first optical candidate

The selected VRT path also includes SpyNet optical-flow estimation, adjacent-frame forward/backward flow, nearest-four/bilinear feature warping, 3D convolutional feature extraction, spatial down/up sampling and skip connections, deformable convolution/parallel feature alignment, GEGLU feed-forward blocks, reconstruction convolutions, ×4 upsampling, residual interpolation, and output conversion.

None is included in the first candidate optical mapping. Keep these in the electronic baseline and complete-system accounting. Flow estimation and data movement may dominate even if a small attention sub-operation is accelerated.

## 7. Official evaluation boundary

The official test harness reports PSNR, SSIM, PSNR-Y and SSIM-Y. It clamps output and ground truth to [0,1], converts to 8-bit values, and computes metrics with border=0. It averages metrics per sequence and then across sequences.

- Primary metrics: PSNR and SSIM.
- Luma metrics: PSNR-Y and SSIM-Y.
- LPIPS is not part of this upstream harness; if added, report separately.
- No benchmark result is claimed by this source trace.

The runtime benchmark must preserve the exact checkpoint, REDS4 folders, sequence IDs, preprocessing, test tiling, and metric code. The 64×64 crop is diagnostic only.

## 8. G1 completion state

| G1 item | Status |
|---|---|
| Identify official model/repository/task | SOURCE_REPORTED — complete |
| Pin upstream source commit and key blobs | SOURCE_REPORTED — complete |
| Freeze task config and distinguish six-frame window from `pa_frames=2` | SOURCE_REPORTED — complete |
| Trace mutual-attention and six-frame self-attention blocks | DERIVED from source — complete |
| Classify runtime Q/K/V versus learned parameters | DERIVED from source — complete |
| Download and hash checkpoint | PENDING |
| Materialize REDS4 and hash trace sample | PENDING |
| Capture actual Q/K/V and attention statistics | PENDING |
| Run official full REDS4 electronic baseline and record PSNR/SSIM | PENDING |

**G1 status:** source-level workload/operator trace is complete. Runtime tensor capture and full electronic benchmark are not complete. Do not close G1 until the pending items are recorded.

## 9. Next execution protocol

1. Clone VRT and checkout the exact upstream commit above in a controlled CUDA/PyTorch environment.
2. Download official release `v0.0` checkpoint; record SHA-256, byte size, URL and date.
3. Materialize official REDS4 LQ/GT folders; record archive source, sequence IDs, file counts and hashes for the selected crop.
4. Use the official dataset loader; capture sequence `000`, first six sorted LQ frames, top-left 64×64 crop; preserve exact filenames and tensor hash.
5. Load task-001 model with strict checkpoint loading.
6. Instrument `stage1.residual_group1.blocks[0].attn` and `stage1.residual_group2.blocks[0].attn` to capture Q/K/V shapes, raw QKᵀ shape/statistics, softmax output shape/statistics, attention×V output shape/statistics, dtype and device.
7. Preserve electronic output for the same input and record runtime, peak memory and numerical reproducibility.
8. Run the unmodified official REDS4 command for the electronic task-quality baseline.

Instrumentation must not change weights, attention equations, preprocessing or official benchmark settings. Keep diagnostic trace and official benchmark as separate passes.

## 10. Decision after G1

After runtime capture, derive an abstract Q/K score schedule for the mutual branch; determine whether it can be transformed into a KKA-compatible interference computation; account for V aggregation, softmax/normalization, projection, buffering and data movement; compare numerical error and task metrics against the electronic baseline; then decide whether a small device experiment is justified.

No photonic topology is selected. No six-frames-to-six-paths mapping is made. No paid Tidy3D/FlexCompute simulation is authorized.

## 11. Source map

All line references refer to pinned upstream commit `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`.

- README: task name, six-frame training label, REDS4 dataset and official test command.
- `main_test_vrt.py` lines 158–169 and 235–247: task config and checkpoint download/load.
- `main_test_vrt.py` lines 268–369: official test tiling.
- `models/network_vrt.py` lines 588–676: QKV, mutual splits, cross-attention, softmax and V aggregation.
- `models/network_vrt.py` lines 728–852: TMSA window partition and attention call.
- `models/network_vrt.py` lines 855–936: TMSAG block schedule.
- `models/network_vrt.py` lines 995–1127: Stage mutual/self groups and parallel warping.
- `models/network_vrt.py` lines 1417–1599: VRT forward, flow generation and feature stages.
- `data/dataset_video_test.py` lines 18–137: REDS4 sequence loading and tensor construction.

**Current decision:** VRT task 001 / REDS4 is the frozen G1 candidate. Primary first operator: Stage 1 first two-frame-window mutual-attention block. Companion: six-frame-window self-attention block. Source trace complete; actual activation capture and official baseline execution pending.


### Runtime capture harness

A CUDA diagnostic harness is now committed at:
[`scripts/video_g1/trace_vrt_g1.py`](../../scripts/video_g1/trace_vrt_g1.py)

It loads the official task-001 configuration and checkpoint strictly, obtains a six-frame crop through the upstream `VideoRecurrentTestDataset` loader, hashes the checkpoint/input/frame files, instruments the primary mutual-attention and six-frame self-attention modules, records runtime Q/K/V, raw QKᵀ, post-bias logits, softmax and attention×V summaries, and stops after Stage 1's first six-frame self-attention block. Optional `--save-tensors` preserves the captured tensors.

Run from the pinned VRT checkout after installing its requirements:

```bash
python /path/to/eis-open-vlpi-vlsi-conductor/scripts/video_g1/trace_vrt_g1.py \
  --lq-root testsets/REDS4/sharp_bicubic \
  --gt-root testsets/REDS4/GT \
  --checkpoint model_zoo/vrt/001_VRT_videosr_bi_REDS_6frames.pth \
  --sequence 000 \
  --output-dir g1_vrt_trace \
  --save-tensors
```

The harness is committed but has **not** been executed in this session. Its runtime results must be retained as a separate artifact; the source-derived shapes above are not substitutes for measured activation statistics.
