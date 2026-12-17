"""Synthetic tests for no-op VRT trace hooks (requires PyTorch)."""
import unittest

import torch
from torch import nn

from scripts.video_g1.trace_hooks import install_attention_trace, install_io_trace


class SyntheticWindowAttention(nn.Module):
    def __init__(self):
        super().__init__()
        self.scale = 0.5
        self.num_heads = 1
        self.mut_attn = False
        self.softmax = nn.Softmax(dim=-1)

    def attention(self, q, k, v, mask, x_shape, relative_position_encoding=True):
        scores = (q * self.scale) @ k.transpose(-2, -1)
        if mask is not None:
            scores = scores + mask
        probs = self.softmax(scores)
        return (probs @ v).transpose(1, 2).reshape(q.shape[0], x_shape[1], x_shape[2])

    def forward(self, q, k, v):
        return self.attention(q, k, v, None, (q.shape[0], q.shape[2], q.shape[-1]), False)


class TraceHookTests(unittest.TestCase):
    def test_attention_wrapper_returns_exact_original_output(self):
        torch.manual_seed(17)
        reference = SyntheticWindowAttention().eval()
        instrumented = SyntheticWindowAttention().eval()
        q = torch.randn(2, 1, 4, 3)
        k = torch.randn(2, 1, 4, 3)
        v = torch.randn(2, 1, 4, 3)

        expected = reference(q, k, v)
        records = []
        install_attention_trace(instrumented, "synthetic.attn", records)
        actual = instrumented(q, k, v)

        self.assertTrue(torch.equal(expected, actual))
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["call_kind"], "self")
        self.assertEqual(records[0]["token_count"], 4)
        self.assertEqual(records[0]["diagnostic_vs_upstream_max_abs_diff"], 0.0)

    def test_projection_hooks_do_not_change_layer_output(self):
        torch.manual_seed(23)
        reference = nn.Linear(5, 7).eval()
        instrumented = nn.Linear(5, 7).eval()
        instrumented.load_state_dict(reference.state_dict())
        x = torch.randn(2, 3, 5)

        expected = reference(x)
        records = []
        install_io_trace(instrumented, "synthetic.proj", records)
        actual = instrumented(x)

        self.assertTrue(torch.equal(expected, actual))
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["event"], "module_io")
        self.assertEqual(records[0]["input"]["shape"], [2, 3, 5])
        self.assertEqual(records[0]["output"]["shape"], [2, 3, 7])


if __name__ == "__main__":
    unittest.main()
