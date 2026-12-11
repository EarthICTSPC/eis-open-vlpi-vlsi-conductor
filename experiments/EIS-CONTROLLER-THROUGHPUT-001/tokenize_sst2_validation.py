#!/usr/bin/env python3
"""Deterministic SST-2 validation tokenization characterization.

No model weights are loaded and no inference is performed. The script records
source artifact identity, tokenizer identity, per-example token counts,
candidate truncation incidence, and candidate dynamic-padding tensor shapes.
"""
from __future__ import annotations

import hashlib
import json
import platform
import statistics
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import transformers
import tokenizers
import huggingface_hub
from huggingface_hub import hf_hub_download
from transformers import DistilBertTokenizerFast

DATASET_ID = "stanfordnlp/sst2"
DATASET_REVISION = "8d51e7e4887a4caaa95b3fbebbf53c0490b58bbb"
DATASET_FILE = "data/validation-00000-of-00001.parquet"
MODEL_ID = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"
MODEL_REVISION = "1152b0bf3149609f501de68c9b40550676279c20"
TOKENIZER_VOCAB_FILE = "vocab.txt"
EXPECTED_ROWS = 872
CANDIDATE_MAX_LENGTHS = [64, 96, 128, 256, 512]
CANDIDATE_BATCH_SIZES = [1, 8, 16, 32]
OUT = Path(__file__).resolve().parent / "build" / "sst2_tokenization"
OUT.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def percentile(values: list[int], p: float) -> float:
    return float(np.percentile(np.asarray(values, dtype=np.float64), p, method="linear"))


def main() -> None:
    parquet_path = Path(hf_hub_download(
        repo_id=DATASET_ID,
        repo_type="dataset",
        filename=DATASET_FILE,
        revision=DATASET_REVISION,
    ))
    dataset_sha256 = sha256_file(parquet_path)
    table = pq.read_table(parquet_path, columns=["idx", "sentence", "label"])
    rows = table.to_pylist()
    if len(rows) != EXPECTED_ROWS:
        raise RuntimeError(f"Expected {EXPECTED_ROWS} validation rows, got {len(rows)}")
    if any(row["label"] not in (0, 1) for row in rows):
        raise RuntimeError("Validation split contains an unexpected label")
    if len({row["idx"] for row in rows}) != EXPECTED_ROWS:
        raise RuntimeError("Validation split has duplicate idx values")

    # Load the tokenizer vocabulary directly from the same immutable model
    # revision. This avoids AutoTokenizer's tokenizer_config.json discovery
    # path while retaining the model's DistilBERT/WordPiece tokenizer.
    vocab_path = Path(hf_hub_download(
        repo_id=MODEL_ID,
        filename=TOKENIZER_VOCAB_FILE,
        revision=MODEL_REVISION,
    ))
    vocab_sha256 = sha256_file(vocab_path)
    tokenizer = DistilBertTokenizerFast(
        vocab_file=str(vocab_path),
        do_lower_case=True,
        model_max_length=512,
    )
    if tokenizer.vocab_size != 30522:
        raise RuntimeError(f"Unexpected tokenizer vocabulary size: {tokenizer.vocab_size}")
    if (tokenizer.pad_token_id, tokenizer.cls_token_id, tokenizer.sep_token_id) != (0, 101, 102):
        raise RuntimeError("Tokenizer special-token IDs do not match the pinned DistilBERT vocabulary")

    sentences = [row["sentence"] for row in rows]
    encoded = tokenizer(
        sentences,
        add_special_tokens=True,
        truncation=False,
        padding=False,
        return_attention_mask=True,
    )
    token_counts = [len(ids) for ids in encoded["input_ids"]]
    if len(token_counts) != EXPECTED_ROWS or any(n <= 0 for n in token_counts):
        raise RuntimeError("Unexpected tokenization result cardinality or empty encoding")

    per_example = []
    for row, ids, mask, count in zip(rows, encoded["input_ids"], encoded["attention_mask"], token_counts):
        per_example.append({
            "idx": int(row["idx"]),
            "label": int(row["label"]),
            "token_count_including_special_tokens": int(count),
            "attention_mask_sum": int(sum(mask)),
            "sentence_sha256": hashlib.sha256(row["sentence"].encode("utf-8")).hexdigest(),
        })
    per_example_path = OUT / "per_example_token_counts.json"
    per_example_path.write_text(json.dumps(per_example, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    truncation = {}
    for limit in CANDIDATE_MAX_LENGTHS:
        clipped = sum(count > limit for count in token_counts)
        truncation[str(limit)] = {
            "examples_truncated": clipped,
            "fraction_truncated": clipped / EXPECTED_ROWS,
            "examples_not_truncated": EXPECTED_ROWS - clipped,
        }

    padding_shapes = {}
    for batch_size in CANDIDATE_BATCH_SIZES:
        batch_shapes = []
        for start in range(0, EXPECTED_ROWS, batch_size):
            batch = tokenizer(
                sentences[start:start + batch_size],
                add_special_tokens=True,
                truncation=False,
                padding=True,
                return_tensors="np",
            )
            batch_shapes.append({
                "batch_rows": int(batch["input_ids"].shape[0]),
                "sequence_width": int(batch["input_ids"].shape[1]),
            })
        widths = [item["sequence_width"] for item in batch_shapes]
        padding_shapes[str(batch_size)] = {
            "batch_count": len(batch_shapes),
            "input_ids_shape_per_batch": "variable_batch_rows x batch_max_token_length",
            "observed_batch_sequence_width_min": min(widths),
            "observed_batch_sequence_width_p50": percentile(widths, 50),
            "observed_batch_sequence_width_p95": percentile(widths, 95),
            "observed_batch_sequence_width_max": max(widths),
            "last_batch_rows": batch_shapes[-1]["batch_rows"],
            "all_batch_shapes": batch_shapes,
        }

    summary = {
        "schema_version": "eis.sst2-tokenization-characterization.v0.1",
        "status": "TOKENIZATION_MEASURED_SEQUENCE_AND_BATCH_POLICY_NOT_FROZEN",
        "experiment": "EIS-SST2-TOKENIZATION-001",
        "dataset": {
            "repo_id": DATASET_ID,
            "revision": DATASET_REVISION,
            "file": DATASET_FILE,
            "file_sha256": dataset_sha256,
            "split": "validation",
            "row_count": len(rows),
            "row_order": "PARQUET_SOURCE_ORDER_PRESERVED",
            "labels": {"0": "negative", "1": "positive"},
        },
        "tokenizer": {
            "repo_id": MODEL_ID,
            "revision": MODEL_REVISION,
            "vocab_file": TOKENIZER_VOCAB_FILE,
            "vocab_file_sha256": vocab_sha256,
            "class": tokenizer.__class__.__name__,
            "is_fast": bool(tokenizer.is_fast),
            "vocab_size": int(tokenizer.vocab_size),
            "model_max_length": int(tokenizer.model_max_length),
            "padding_side": tokenizer.padding_side,
            "truncation_side": tokenizer.truncation_side,
            "pad_token_id": tokenizer.pad_token_id,
            "cls_token_id": tokenizer.cls_token_id,
            "sep_token_id": tokenizer.sep_token_id,
            "add_special_tokens": True,
            "special_tokens_added_per_sentence": len(tokenizer.build_inputs_with_special_tokens([])),
        },
        "token_length_distribution_including_special_tokens": {
            "count": len(token_counts),
            "min": min(token_counts),
            "p50": percentile(token_counts, 50),
            "p90": percentile(token_counts, 90),
            "p95": percentile(token_counts, 95),
            "p99": percentile(token_counts, 99),
            "max": max(token_counts),
            "mean": statistics.mean(token_counts),
            "population_stddev": statistics.pstdev(token_counts),
            "histogram_exact_length": {
                str(length): token_counts.count(length) for length in sorted(set(token_counts))
            },
        },
        "candidate_truncation": truncation,
        "candidate_dynamic_padding_batch_shapes": padding_shapes,
        "runtime": {
            "python": platform.python_version(),
            "transformers": transformers.__version__,
            "tokenizers": tokenizers.__version__,
            "huggingface_hub": huggingface_hub.__version__,
            "numpy": np.__version__,
            "pyarrow": __import__("pyarrow").__version__,
            "inference_performed": False,
            "model_weights_downloaded_or_loaded": False,
        },
        "interpretation": {
            "sequence_length_policy_frozen": False,
            "batch_size_policy_frozen": False,
            "concurrency_frozen": False,
            "controller_budgets_derived": False,
            "note": "Candidate lengths and batch sizes are characterization points only; no policy is selected by this experiment.",
        },
        "per_example_file": per_example_path.name,
        "per_example_file_sha256": sha256_file(per_example_path),
    }
    summary_path = OUT / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": summary["status"],
        "rows": len(rows),
        "dataset_sha256": dataset_sha256,
        "tokenizer_vocab_sha256": vocab_sha256,
        "token_count_min": min(token_counts),
        "token_count_p50": percentile(token_counts, 50),
        "token_count_p95": percentile(token_counts, 95),
        "token_count_max": max(token_counts),
        "candidate_truncation": truncation,
        "summary": str(summary_path),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
