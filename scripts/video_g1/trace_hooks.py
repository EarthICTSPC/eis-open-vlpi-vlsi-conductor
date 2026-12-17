"""No-op PyTorch hooks for source-pinned VRT attention diagnostics."""
from __future__ import annotations

import torch


def tensor_summary(t: torch.Tensor) -> dict:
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


def install_io_trace(layer: torch.nn.Module, label: str, records: list) -> None:
    """Record a layer's input/output without changing either tensor."""
    pending = {}

    def pre_hook(_module, args):
        if args and isinstance(args[0], torch.Tensor):
            pending["input"] = args[0].detach()
        else:
            pending["input"] = None

    def post_hook(_module, _args, output):
        source = pending.pop("input", None)
        if not isinstance(output, torch.Tensor):
            return
        records.append({
            "event": "module_io",
            "module": label,
            "input": tensor_summary(source) if source is not None else None,
            "output": tensor_summary(output),
        })

    layer.register_forward_pre_hook(pre_hook)
    layer.register_forward_hook(post_hook)


def install_attention_trace(module: torch.nn.Module, label: str, records: list, save_dir=None, save_tensors=False) -> None:
    """Wrap WindowAttention.attention; always return the original output."""
    original = module.attention
    call_index = 0

    def traced_attention(q, k, v, mask, x_shape, relative_position_encoding=True):
        nonlocal call_index
        call_index += 1
        n = x_shape[1]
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
        diagnostic_output = (probabilities @ v).transpose(1, 2).reshape(
            q.shape[0], n, x_shape[2]
        )
        upstream_output = original(q, k, v, mask, x_shape, relative_position_encoding)

        if module.mut_attn:
            call_kind = {
                1: "self",
                2: "mutual_cross_half_1",
                3: "mutual_cross_half_2",
            }.get(call_index, "unexpected_additional_call")
        else:
            call_kind = "self"

        record = {
            "event": "attention_call",
            "module": label,
            "call_index": call_index,
            "call_kind": call_kind,
            "token_count": n,
            "query_token_range": [n, 2 * n] if call_kind == "mutual_cross_half_1" else ([0, n] if call_kind == "mutual_cross_half_2" else None),
            "key_value_token_range": [0, n] if call_kind == "mutual_cross_half_1" else ([n, 2 * n] if call_kind == "mutual_cross_half_2" else None),
            "relative_position_encoding": bool(relative_position_encoding),
            "mask_present": mask is not None,
            "q": tensor_summary(q),
            "k": tensor_summary(k),
            "v": tensor_summary(v),
            "raw_qk_before_bias_mask": tensor_summary(raw_qk),
            "attention_logits_after_bias_and_mask": tensor_summary(attention_logits),
            "softmax_probabilities": tensor_summary(probabilities),
            "attention_times_v": tensor_summary(diagnostic_output),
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
                save_dir / f"{label.replace('.', '_')}_{call_kind}_call{call_index}.pt",
            )
        return upstream_output

    module.attention = traced_attention
