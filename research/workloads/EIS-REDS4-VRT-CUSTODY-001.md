# EIS-REDS4-VRT-CUSTODY-001

- Version: 0.1
- Status: blocked pending VRT commercial-use rights clearance and actual artifact custody
- Parent execution work: PR #120, `EIS-REDS4-G1-EXECUTION-001`
- Machine-readable manifest: `research/workloads/EIS-REDS4-VRT-CUSTODY-001.json`

## 1. Custody discovery

The official VRT repository documents task `001_VRT_videosr_bi_REDS_6frames`, evaluated on REDS4. Its README identifies four sequences (000, 011, 015, 020), 100 frames per sequence, and provides a reference command. The repository's `main_test_vrt.py` downloads the model checkpoint and test archive automatically if local files are absent.

The pinned repository commit is `ed9498a9de21d80cde744b9ab5d3986e1a3bac83` (2026-09-08). The pretrained assets are from release `v0.0` (2022-01-18), so code commit and checkpoint release must be recorded as separate versioned artifacts.

## 2. Licensing gate

- The REDS dataset owner page identifies the dataset as CC BY 4.0.
- The VRT repository LICENSE at the pinned code commit is CC BY-NC 4.0.
- The release does not expose a separate checkpoint license or asset SHA-256 digest in GitHub release metadata.
- The VRT model checkpoint and auxiliary SpyNet checkpoint therefore remain blocked for EIS commercial R&D pending explicit rightsholder permission or legal clearance.

Public download availability is not commercial-use permission. Do not download, use, redistribute, or run the VRT implementation/checkpoints for EIS commercial work until this gate is resolved.

## 3. Artifact inventory

| Artifact | Release asset size | SHA-256 | Status |
|---|---:|---|---|
| `testset_REDS4.tar.gz` | 1,098,971,330 bytes | Not computed | Not acquired |
| `001_VRT_videosr_bi_REDS_6frames.pth` | 165,665,559 bytes | Not computed | Not acquired; rights gate |
| `spynet_sintel_final-3d2a1287.pth` | 5,770,711 bytes | Not computed | Not acquired; rights gate |

GitHub release metadata returned no asset digest for these files. A future custody run must compute SHA-256 from actual acquired bytes; never infer or fabricate a hash.

## 4. Required preflight sequence after rights clearance

1. Confirm written commercial-use permission or legal clearance for the VRT code and both checkpoint assets.
2. Acquire REDS4 from the official dataset source or an approved package, preserving attribution and license. If using the VRT release archive, preserve its packaging provenance.
3. Acquire the exact VRT checkpoint and SpyNet checkpoint from release `v0.0`.
4. Verify each file's byte count against the registry; compute SHA-256 and review/pin the observed hashes in this manifest.
5. Extract the dataset in a controlled environment and run the existing deterministic REDS4 frame-pair manifest builder. Require exactly sequences 000, 011, 015 and 020, with 100 LQ/GT frame pairs each; the script's path and byte-level checks are authoritative.
6. Preserve the extracted dataset manifest digest, per-file hashes, source archive hash and extraction tool/version.
7. Stage all artifacts locally and disable network access during inference. The official downloader does not provide an adequate hash-verification gate and must not be allowed to fetch mutable/unverified artifacts during a benchmark.
8. Verify the checkpoint loads strictly under the pinned code commit. Record Python, PyTorch, CUDA, driver, GPU model, library lockfile and runtime environment.
9. Only then dispatch the full REDS4 GPU baseline on an explicitly authorized GPU runner.

## 5. Baseline execution and evidence

Reference command:

```bash
python main_test_vrt.py \
  --task 001_VRT_videosr_bi_REDS_6frames \
  --folder_lq testsets/REDS4/sharp_bicubic \
  --folder_gt testsets/REDS4/GT \
  --tile 40 128 128 \
  --tile_overlap 2 20 20
```

The full benchmark must preserve per-sequence output metrics and the official implementation's aggregate metrics. Record PSNR, SSIM, PSNR-Y and SSIM-Y, with evaluation implementation and color-space conversion pinned. Preserve outputs, logs, per-frame results, run manifest and all input/checkpoint hashes.

The existing six-frame 64×64 attention trace is a separate diagnostic. It is not a substitute for the full four-sequence REDS4 benchmark, nor an energy measurement.

Energy instrumentation is a separate run boundary: record GPU telemetry and sampling cadence, CPU/RAM energy where available, idle baseline, wall-clock timing, warm-up and repeated trials. If energy telemetry is unavailable, the run may establish quality/runtime but must not claim energy results.

## 6. Acceptance status

- [x] Official task, dataset sequence inventory and reference command identified.
- [x] Release asset names, sizes and URLs recorded from GitHub release metadata.
- [x] Dataset and VRT code license distinction recorded.
- [ ] Commercial-use permission/legal clearance for VRT code and checkpoint assets.
- [ ] Dataset archive and extracted frame hashes recorded.
- [ ] VRT checkpoint and SpyNet checkpoint hashes recorded.
- [ ] Strict checkpoint load verified on pinned code commit.
- [ ] GPU runner available and authorized.
- [ ] Full REDS4 quality/runtime baseline executed.
- [ ] Energy telemetry captured and independently checked.

Until the remaining gates pass, `WL-2026-001` remains `INCONCLUSIVE`. No dataset or checkpoint bytes have been acquired by this work package.
