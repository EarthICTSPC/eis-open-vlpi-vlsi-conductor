# EIS-REDS4-G1-EXECUTION-001

**Status:** Execution specification staged; measured run blocked pending pinned inputs and GPU-capable runner  
**Workload:** `WL-2026-001` / `EIS-VIDEO-VSR4-REDS4-001`  
**Date:** 2026-12-16  
**Parent:** Step 5 deterministic acceptance gate (PR #119)

## 1. Purpose and decision boundary

Execute the official VRT video super-resolution implementation on REDS4 as the electronic reference workload. Produce reproducible software measurements and runtime operator evidence before choosing an EIS optical topology, optical lane count, or tapeout pad ring.

This work package does **not** claim KKA equivalence, photonic performance, energy savings, or physical qualification. It does not authorize paid simulation.

## 2. Pinned workload definition

- Model/configuration: official VRT `001_VRT_videosr_bi_REDS_6frames`.
- Dataset: REDS4 clips `000`, `011`, `015`, and `020`; expected evaluation set: 400 frames.
- Low-resolution inputs: `testsets/REDS4/sharp_bicubic`.
- Ground truth: `testsets/REDS4/GT`.
- Checkpoint: official checkpoint for the exact six-frame VRT configuration. Record the resolved source URL, file size, SHA-256, and acquisition timestamp; do not substitute a similarly named checkpoint.
- Source revision already identified for the EIS operator trace: `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`. Confirm that this revision is the actual executable source used for the run and record the upstream repository URL and commit.
- Pin and record the inference `--tile` setting, overlap, padding, precision, device, software versions, and all other command-line/configuration overrides.

No checkpoint or dataset hash is currently asserted by this document. Hashes must be generated from the actual bytes used by the run.

## 3. Execution sequence

### G1.0 — Input custody

1. Obtain the official REDS4 evaluation inputs and matching GT.
2. Obtain the official six-frame VRT checkpoint.
3. Create a machine-readable manifest containing relative path, byte size, SHA-256, clip ID, frame ID, and role (`input` or `ground_truth`) for every frame.
4. Hash the checkpoint and source/configuration files.
5. Verify the four expected clip IDs and 400 input/GT frame pairs. Report missing, duplicate, unexpected, or mismatched frames as a hard failure.
6. Preserve original files; do not silently resize, rename, reorder, or normalize source data.

**Gate:** no inference until the checkpoint, source/configuration, input and GT manifests are complete and independently hash-verified. The upstream repository's reference command is:\n\n```bash\npython main_test_vrt.py \\\n  --task 001_VRT_videosr_bi_REDS_6frames \\\n  --folder_lq testsets/REDS4/sharp_bicubic \\\n  --folder_gt testsets/REDS4/GT \\\n  --tile 40 128 128 \\\n  --tile_overlap 2 20 20\n```

### G1.1 — Quality baselines

Run and retain separate outputs for:

- Bicubic baseline on the exact REDS4 inputs.
- Official electronic VRT baseline using the pinned six-frame checkpoint and pinned `--tile` configuration.

For both, record per-frame and aggregate PSNR and SSIM, metric implementation/version, color space, border shaving/cropping convention, numeric range, and aggregation method. Record LPIPS separately, including model/version, input normalization, and aggregation. Do not mix LPIPS into PSNR/SSIM averages.

Retain prediction images or lossless arrays, metric JSON, stdout/stderr, command line, environment lock, and hashes.

### G1.2 — Runtime operator capture

Instrument the actual execution path, not a reconstructed graph. Capture tensor metadata and values or content-addressed tensor artifacts at:

- Q, K, and V projection outputs;
- mutual-attention QK score computation (both directional terms where present);
- self-attention score computation;
- electronic SoftMax inputs and outputs at every actual site;
- attention-weighted V aggregation;
- the corresponding residual/output projection boundaries.

For every capture record operator/site ID, invocation index, tensor shape, dtype, layout/strides, device, scale/range, source-code location, and artifact SHA-256. Record whether the capture is exact, sampled, or summarized. If full tensor capture is too large, retain a deterministic sampling specification and exact aggregate checks; do not describe sampled evidence as a complete trace.

The previously recorded source-level trace (mutual attention: 192 windows × 128 tokens × 6 heads × 20 features; companion self-attention: 64 windows × 384 tokens × 6 heads) is a hypothesis/inspection aid only. Reconcile these figures against runtime instrumentation. Do not use them as measured invocation counts or as a substitute for captures.

### G1.3 — Reproducibility and acceptance

The result package must include:

- source repository and exact commit;
- checkpoint SHA-256;
- REDS4 manifest SHA-256 and per-file hashes;
- exact commands/configuration, including `--tile`;
- hardware, driver, framework and dependency versions;
- bicubic and electronic VRT prediction/metric artifacts;
- runtime Q/K/V, score, SoftMax and V aggregation evidence;
- PSNR, SSIM and LPIPS with definitions and units;
- operator graph, SoftMax-site inventory, and a site-by-site proposed KKA substitution map;
- limitations, nondeterminism, unresolved obligations, and resource measurements where instrumented.

Submit these artifacts through `WL-2026-001` and the existing deterministic acceptance gate. Missing inputs or metrics remain `INCONCLUSIVE`; malformed hashes or unsupported no-SoftMax claims are `REJECT`. A green test of the gate is not a REDS4 benchmark.

## 4. Execution environment

A GPU-capable runner is required for the representative electronic VRT baseline. CPU-only execution may be used for installation, import, data-integrity, and instrumentation smoke tests, but it must be labelled diagnostic and must not be reported as the representative quality/performance baseline.

At the time this execution specification was staged, this workstream had no verified local REDS4 dataset, checkpoint bytes, input hashes, or GPU benchmark result available to the Conductor. Therefore no benchmark is claimed as executed.

## 5. Physical interface implications — deliberately not frozen

Keep these quantities separate in all design reviews:

1. **Optical ports:** optical operand inputs/outputs and monitor taps.
2. **Electrical bond pads:** modulator drive, heater tuning, monitor photodiode/TIA, bias, clocks/synchronization, and control/test access.
3. **Package connections:** fiber array/edge couplers, electrical package pins, and any external laser connections.

The Tian 10×1 arrangement must be counted at three different levels:

- **Logical operand/modulation channels:** ten independently modulated A signals, A_i, and one B(t) signal that is broadcast internally to the ten B_i paths. This is an 11-channel operand-generation arrangement; it does **not** imply eleven external optical fiber inputs.
- **External optical package interface:** the paper describes light entering through an edge coupler, being split and routed internally, with the output received through a grating-coupler array/fiber array. The external optical port count is therefore a different quantity from the 10+1 internal operand channels.
- **Electrical heater-control pads:** the reported chip has 11 MZI cells, each with one external and two internal thermal phase shifters. The paper states that each phase-shifter trace is routed to an individual edge pad, while grounds are shared by MZI column. This implies 33 individual heater signal pads plus shared ground pad(s); the paper text does not specify enough to assert a single exact total including grounds and all other package/test connections.

Thus, if the phrase “10 pads plus 1 pad” means the ten A data/modulation channels plus the shared B data/modulation channel, it describes the logical operand interface, not the full physical bond-pad ring. If it means physical heater bond pads, it is not the complete Tian heater-pad count: each of the 11 MZIs has three separately driven phase shifters.

For EIS, do not inherit Tian's thermal-heater pad count automatically. Our SOI VLPI–VLSI design may use a different modulator/control strategy. Keep separate counts for optical edge/fiber couplers, independent high-speed data-drive channels, thermal or electro-optic tuning/control pads, detector/monitor/TIA connections, grounds, bias, clock/synchronization, and test access.

For EIS video, do not multiply 11 by the number of video frames or pixels: frames are a temporal workload, not automatically distinct physical ports. The actual channel and pad counts depend on the measured runtime schedule, number of simultaneously resident operands, optical replication/tiling, and whether operands are spatially parallel, time-multiplexed, or wavelength-multiplexed.

Do not freeze a total optical-port or electrical-pad count until G1/G2 establish the real operand schedule and the VLPI–VLSI co-design specifies:
- number of simultaneous optical lanes and replicated blocks;
- dynamic versus static Q/K/V and weight programming;
- modulation and heater-control channels;
- detector/monitor channels and TIA/ADC placement;
- clock, synchronization, calibration and test access;
- optical routing, coupling and packaging topology.

## 6. Executable preparation tools

The branch now contains two preparation tools:

- `scripts/video_g1/build_reds4_manifest.py`: hashes every paired input/GT frame, requires the four expected clips, verifies matching relative paths, exactly 100 pairs per clip (400 total by default), rejects unexpected image paths, symlinks and duplicate frame identifiers, and emits a deterministic JSON manifest with a SHA-256 digest.
- `scripts/video_g1/trace_vrt_g1.py`: runs the complete official VRT model on a single six-frame 64×64 crop from one REDS4 sequence and instruments every `WindowAttention` module. It records runtime Q/K/V, QK logits, actual shifted-window mask application, SoftMax probabilities and attention-times-V summaries. It compares the diagnostic attention recomputation against the original upstream method.

Example commands (run from the official VRT checkout, with the EIS repository available at the indicated path):

```bash
python /path/to/eis-open-vlpi-vlsi-conductor/scripts/video_g1/build_reds4_manifest.py \
  --lq-root testsets/REDS4/sharp_bicubic \
  --gt-root testsets/REDS4/GT \
  --output /path/to/eis-artifacts/reds4-input-manifest.json

python /path/to/eis-open-vlpi-vlsi-conductor/scripts/video_g1/trace_vrt_g1.py \
  --lq-root testsets/REDS4/sharp_bicubic \
  --gt-root testsets/REDS4/GT \
  --checkpoint experiments/pretrained_models/001_VRT_videosr_bi_REDS_6frames.pth \
  --sequence 000 --crop-y 0 --crop-x 0 --device cuda \
  --output-dir /path/to/eis-artifacts/vrt-crop-trace
```

The trace is deliberately a diagnostic crop, not the full 400-frame workload, not a performance/energy benchmark, and not proof of KKA equivalence. It verifies the instrumented runtime path and provides an initial all-attention-module trace on one crop. Full-dataset invocation counts and full-run activation evidence remain required.

Six deterministic unit tests for the input-manifest builder passed in GitHub Actions run #11. The same run also passed `python -m py_compile scripts/video_g1/trace_vrt_g1.py`. The tests cover paired-path mismatch, missing-frame count, unexpected clip, duplicate frame identifier, content-change digest, and deterministic output. This verifies the preparation helper and trace-script syntax only; it does not execute PyTorch/VRT or REDS4 inference.

## 7. Next measurable exit criteria

G1 exits only when the input-custody gate, bicubic baseline, electronic VRT baseline, runtime operator captures, and artifact-backed metric/evidence package are complete and accepted by the deterministic evaluator. Only then should G2 derive the measured operand schedule and compare candidate VLPI–VLSI mappings.
