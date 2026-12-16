#!/usr/bin/env python3
"""Capture real Q/K/V and attention statistics for a pinned VRT G1 crop.

Run from the pinned JingyunLiang/VRT checkout, with its requirements installed.
This runs the complete model on the first six frames of one 64x64 REDS4 crop
and instruments every WindowAttention module. It is a runtime diagnostic, not
the 400-frame benchmark and not a performance/energy measurement.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path

import torch

from data.dataset_video_test import VideoRecurrentTestDataset
from models.network_vrt import VRT


TASK = "001_VRT_videosr_bi_REDS_6frames"
UPSTREAM_COMMIT = "ed9498a9de21d80cde744b9ab5d3986e1a3bac83"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tensor_sha256(t: torch.Tensor) -> str:
    raw = t.detach().contiguous().cpu().numpy().tobytes()
    return hashlib.sha256(raw).hexdigest()


def summary(t: torch.Tensor) -> dict:
    x = t.detach().float()
    return {
        "shape": list(t.shape),
        "dtype": str(t.dtype),
        "min": float(x.min().item()),
        "max": float(x.max().item()),
        "mean": float(x.mean().item()),
        "std": float(x.std(unbiased=False).item()),
        "finite": bool(torch.isfinite(x).all().item()),
        "device": str(t.device),
        "stride": list(t.stride()),
    }


def install_attention_trace(module: torch.nn.Module, label: str, records: list, save_dir: Path, save_tensors: bool):
    original = module.attention
    call_index = 0

    def traced_attention(q, k, v, mask, x_shape, relative_position_encoding=True):
        nonlocal call_index
        call_index += 1
        n = x_shape[1]

        # Reproduce the upstream attention math for diagnostics only.
        raw_qk = (q * module.scale) @ k.transpose(-2, -1)
        logits = raw_qk
        if relative_position_encoding:
            bias = module.relative_position_bias_table[
                module.relative_position_index[:n, :n].reshape(-1)
            ].reshape(n, n, -1)
            logits = logits + bias.permute(2, 0, 1).unsqueeze(0)

        if mask is None:
            attention_logits = logits
        else:
            nw = mask.shape[0]
            logits_view = logits.view(q.shape[0] // nw, nw, module.num_heads, n, n)
            attention_logits = (
                logits_view + mask[:, :n, :n].unsqueeze(1).unsqueeze(0)
            ).view(-1, module.num_heads, n, n)
        probabilities = module.softmax(attention_logits)

        diagnostic_output = (probabilities @ v).transpose(1, 2).reshape(q.shape[0], n, x_shape[2])
        upstream_output = original(q, k, v, mask, x_shape, relative_position_encoding)

        record = {
            "module": label,
            "call_index": call_index,
            "relative_position_encoding": bool(relative_position_encoding),
            "mask_present": mask is not None,
            "q": summary(q),
            "k": summary(k),
            "v": summary(v),
            "raw_qk_before_bias_mask": summary(raw_qk),
            "attention_logits_after_bias_and_mask": summary(attention_logits),
            "softmax_probabilities": summary(probabilities),
            "attention_times_v": summary(diagnostic_output),
            "diagnostic_vs_upstream_max_abs_diff": float(
                (diagnostic_output - upstream_output).abs().max().item()
            ),
        }
        records.append(record)

        if save_tensors:
            torch.save(
                {
                    "q": q.detach().cpu(),
                    "k": k.detach().cpu(),
                    "v": v.detach().cpu(),
                    "raw_qk_before_bias_mask": raw_qk.detach().cpu(),
                    "attention_logits_after_bias_and_mask": attention_logits.detach().cpu(),
                    "softmax_probabilities": probabilities.detach().cpu(),
                    "attention_times_v": diagnostic_output.detach().cpu(),
                },
                save_dir / f"{label.replace('.', '_')}_call{call_index}.pt",
            )

        # Return the original implementation's result, not the diagnostic copy.
        return upstream_output

    module.attention = traced_attention


def build_model(checkpoint: Path, device: torch.device) -> VRT:
    model = VRT(
        upscale=4,
        img_size=[6, 64, 64],
        window_size=[6, 8, 8],
        depths=[8, 8, 8, 8, 8, 8, 8, 4, 4, 4, 4, 4, 4],
        indep_reconsts=[11, 12],
        embed_dims=[120, 120, 120, 120, 120, 120, 120, 180, 180, 180, 180, 180, 180],
        num_heads=[6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6],
        pa_frames=2,
        deformable_groups=12,
    )
    state = torch.load(checkpoint, map_location="cpu")
    state = state["params"] if isinstance(state, dict) and "params" in state else state
    model.load_state_dict(state, strict=True)
    return model.to(device).eval()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lq-root", type=Path, required=True, help="REDS4/sharp_bicubic")
    parser.add_argument("--gt-root", type=Path, required=True, help="REDS4/GT")
    parser.add_argument("--checkpoint", type=Path, required=True, help="official task-001 .pth")
    parser.add_argument("--sequence", default="000")
    parser.add_argument("--crop-y", type=int, default=0)
    parser.add_argument("--crop-x", type=int, default=0)
    parser.add_argument("--output-dir", type=Path, default=Path("g1_vrt_trace"))
    parser.add_argument("--save-tensors", action="store_true")
    parser.add_argument(
        "--device", choices=("cuda", "cpu"), default="cuda",
        help="Execution device. CPU is diagnostic-only and is not a GPU performance baseline.",
    )
    args = parser.parse_args()

    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is unavailable. Use --device cpu for a diagnostic trace.")
    device = torch.device(args.device)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    dataset = VideoRecurrentTestDataset(
        {
            "dataroot_gt": str(args.gt_root),
            "dataroot_lq": str(args.lq_root),
            "sigma": 0,
            "num_frame": -1,
            "cache_data": False,
        }
    )
    if args.sequence not in dataset.folders:
        raise ValueError(f"Sequence {args.sequence!r} not found; available={dataset.folders}")
    sample = dataset[dataset.folders.index(args.sequence)]
    lq = sample["L"]
    paths = sample["lq_path"]
    if lq.shape[0] < 6:
        raise ValueError(f"Need at least 6 frames, found {lq.shape[0]}")

    y, x = args.crop_y, args.crop_x
    clip = lq[:6, :, y : y + 64, x : x + 64].unsqueeze(0).contiguous()
    if tuple(clip.shape) != (1, 6, 3, 64, 64):
        raise ValueError(f"Expected [1,6,3,64,64] crop; got {tuple(clip.shape)}")

    checkpoint_sha = sha256_file(args.checkpoint)
    clip_sha = tensor_sha256(clip)
    selected_paths = [str(p) for p in paths[:6]]
    selected_hashes = [sha256_file(Path(p)) for p in selected_paths]

    model = build_model(args.checkpoint, device)
    clip = clip.to(device)

    records = []
    attention_modules = [
        (name, module)
        for name, module in model.named_modules()
        if name and hasattr(module, "qkv_self") and hasattr(module, "attention")
    ]
    if not attention_modules:
        raise RuntimeError("No VRT WindowAttention modules found; model structure changed")
    for name, module in attention_modules:
        install_attention_trace(module, name, records, args.output_dir, args.save_tensors)

    torch.manual_seed(0)
    with torch.no_grad():
        _ = model(clip)

    result = {
        "status": "RUNTIME_ACTIVATION_TRACE_CAPTURED",
        "upstream_repository": "https://github.com/JingyunLiang/VRT",
        "upstream_commit": UPSTREAM_COMMIT,
        "task": TASK,
        "environment": {
            "python": platform.python_version(),
            "pytorch": torch.__version__,
            "cuda_runtime": torch.version.cuda,
            "device_type": device.type,
            "device_name": torch.cuda.get_device_name(0) if device.type == "cuda" else platform.processor() or "CPU",
            "execution_class": "GPU_RUNTIME_DIAGNOSTIC" if device.type == "cuda" else "CPU_DIAGNOSTIC_NOT_PERFORMANCE_BASELINE",
        },
        "checkpoint": {
            "path": str(args.checkpoint),
            "bytes": args.checkpoint.stat().st_size,
            "sha256": checkpoint_sha,
        },
        "input": {
            "sequence": args.sequence,
            "shape": list(lq[:6, :, y : y + 64, x : x + 64].shape),
            "dtype": str(lq.dtype),
            "crop_y": y,
            "crop_x": x,
            "tensor_sha256": clip_sha,
            "frame_paths": selected_paths,
            "frame_sha256": selected_hashes,
        },
        "trace_records": records,
        "notes": [
            "Full VRT forward on a single six-frame 64x64 crop only; not the 400-frame REDS4 benchmark.",
            "Every WindowAttention module in the model is instrumented for this crop.",
            "The original upstream attention method's output is returned.",
            "The logged attention logits include the actual shifted-window mask when present.",
            "Q/K/V, attention logits, SoftMax probabilities and attention-times-V summaries are runtime values for this crop.",
            "CPU execution is diagnostic-only and must not be represented as a GPU performance or energy baseline.",
            "The trace does not establish full-dataset invocation counts, end-to-end quality, energy, or KKA equivalence.",
        ],
    }
    out = args.output_dir / "runtime_trace.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    torch.save(clip.detach().cpu(), args.output_dir / "input_clip.pt")
    print(out)


if __name__ == "__main__":
    main()
