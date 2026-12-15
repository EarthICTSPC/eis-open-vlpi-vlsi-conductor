# EIS-VRT-REDS4-G1-CPU-FEASIBILITY-001

**Status:** CPU instrumentation unit test PASS; full pinned-VRT CPU execution NOT YET RUN.  
**Date:** 2026-12-14  
**Track:** `arch/eis-video-spatiotemporal-photonic-operator-001`  
**Purpose:** Remove CUDA as a prerequisite for an initial diagnostic activation trace without misrepresenting CPU results as a GPU performance baseline.

## 1. Change made

Updated `scripts/video_g1/trace_vrt_g1.py` to accept:

- `--device cuda` (default; preserves the previous execution default).
- `--device cpu` (explicit diagnostic-only path).

CUDA requests still fail clearly if CUDA is unavailable. CPU traces record:

- `device_type=cpu`;
- `execution_class=CPU_DIAGNOSTIC_NOT_PERFORMANCE_BASELINE`.

GPU traces record `execution_class=GPU_RUNTIME_DIAGNOSTIC`. The output notes explicitly prohibit treating CPU execution as a GPU performance or energy baseline. No model equations, weights, preprocessing, selected layers, or trace semantics were intentionally changed.

Implementation commit: `fdd0f26f5bb609932c1cdd1e313f5d90f76aec17`.

## 2. CPU instrumentation test

Environment: PyTorch `2.10.0+cpu`; CUDA unavailable.

A deterministic synthetic attention module exercised the trace wrapper on CPU. Checks:

| Check | Result |
|---|---|
| Trace wrapper returns the original attention output exactly | PASS |
| Q/K/V summaries recorded | PASS |
| QK, softmax and attention-times-V summaries recorded | PASS |
| All tested softmax values finite | PASS |
| Optional tensor artifact written | PASS |
| Diagnostic output vs. original output max absolute difference | 0.0 |

This establishes that the instrumentation logic can execute on CPU and preserve the tested attention output for the synthetic module.

## 3. What this does not establish

This was **not** an execution of the pinned VRT model. It did not load the official checkpoint or REDS4 data, exercise VRT's complete Stage 1 path, capture real model activations, establish CPU runtime feasibility for the full diagnostic crop, or produce benchmark/energy evidence.

The following remain pending:

1. Run the revised harness against pinned VRT commit `ed9498a9de21d80cde744b9ab5d3986e1a3bac83` using the official task-001 checkpoint and REDS4 files.
2. Confirm strict checkpoint loading and successful capture of both target attention modules on CPU.
3. Record actual runtime, memory, hashes, tensor summaries, and any numerical comparison.
4. Keep the GPU performance baseline separate and open.

## 4. CPU command

From the pinned VRT checkout, after installing the upstream requirements and materializing the checkpoint and REDS4 files:

```bash
python /path/to/eis-open-vlpi-vlsi-conductor/scripts/video_g1/trace_vrt_g1.py \
  --device cpu \
  --lq-root testsets/REDS4/sharp_bicubic \
  --gt-root testsets/REDS4/GT \
  --checkpoint model_zoo/vrt/001_VRT_videosr_bi_REDS_6frames.pth \
  --sequence 000 \
  --output-dir g1_vrt_trace_cpu \
  --save-tensors
```

A successful CPU trace advances source-to-runtime diagnostic evidence only. It does not close G1, qualify a photonic implementation, or replace the representative GPU baseline.

## 5. Decision

Proceed with the real CPU VRT diagnostic before arranging a CUDA runner. If CPU execution is prohibitively slow or memory-limited, retain the successful instrumentation test and arrange a CUDA runner for the representative trace. No paid simulation, topology selection, or PR #115 changes are authorized by this record.
