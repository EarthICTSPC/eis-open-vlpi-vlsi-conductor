# EIS-SST2-CONTROLLER-WORKLOAD-001

**Version:** 0.1.0  
**Disposition:** SST-2 selected; DistilBERT classifier and tokenizer artifact pinned; tokenization/execution policy and controller budgets remain incomplete.

## Frozen workload definition

The first selected application workload is GLUE SST-2: English, sentence-level, binary sentiment classification over movie-review sentences. Label mapping is `0 = negative`, `1 = positive`. The task metric is accuracy.

The canonical split cardinalities recorded in this profile are:

| Split | Examples | Use |
|---|---:|---|
| Train | 67,349 | Model training / calibration if required |
| Validation | 872 | Initial labeled evaluation set |
| Test | 1,821 | Benchmark submission/evaluation only; labels are hidden in the published dataset |

The data fields are `idx`, `sentence`, and `label`.

The Hugging Face dataset repository is pinned to immutable revision `8d51e7e4887a4caaa95b3fbebbf53c0490b58bbb`. The validation Parquet file is `data/validation-00000-of-00001.parquet`; its downloaded-file SHA-256 is calculated by the CI experiment and will be captured in the evidence artifact.

## Selected digital reference model/tokenizer

**Selected pair:** Hugging Face `distilbert/distilbert-base-uncased-finetuned-sst-2-english`

**Immutable repository revision:** `1152b0bf3149609f501de68c9b40550676279c20`

The model and tokenizer are loaded from the same repository at the same full commit SHA. This pins the classifier weights/configuration and tokenizer files to one immutable repository state rather than the moving `main` branch.

- Model class: `DistilBertForSequenceClassification`
- Task: SST-2 sequence classification
- Labels: `0 = NEGATIVE`, `1 = POSITIVE`
- License reported by the model card: Apache-2.0
- Config dimensions reported by the pinned model configuration:
  - Transformer layers: 6
  - Hidden size: 768
  - Attention heads: 12
  - Feed-forward intermediate size: 3,072
  - Vocabulary size: 30,522
  - Maximum position embeddings: 512
  - Classifier output labels: 2

The model card reports 91.3% accuracy on its dev set; that is source-reported historical model-card information, **not an EIS reproduction, not the acceptance threshold, and not a result measured in this experiment**.

Pinned sources:
- [Model card](https://huggingface.co/distilbert/distilbert-base-uncased-finetuned-sst-2-english)
- [Pinned model configuration](https://huggingface.co/distilbert/distilbert-base-uncased-finetuned-sst-2-english/blob/1152b0bf3149609f501de68c9b40550676279c20/config.json)
- [Pinned revision history](https://huggingface.co/distilbert/distilbert-base-uncased-finetuned-sst-2-english/commits/1152b0bf3149609f501de68c9b40550676279c20)


## Tokenization characterization experiment

A deterministic, headless experiment is now wired into the existing GitHub Actions workflow. It downloads only the pinned validation Parquet file and pinned tokenizer assets; it does not download/load model weights or perform inference.

The experiment records:

- Validation Parquet SHA-256 and row-order/cardinality checks.
- Per-sentence token counts including special tokens, with a sentence hash rather than copying sentence text into the report.
- Token-length min/mean/standard deviation and p50/p90/p95/p99/max.
- Truncation incidence at candidate lengths 64, 96, 128, 256, and 512.
- Dynamic-padding tensor sequence widths for candidate batch sizes 1, 8, 16, and 32, including the final partial batch.
- Exact Python and tokenizer/library versions and tokenizer special-token IDs.

Candidate lengths and batch sizes are diagnostic points only. The experiment deliberately does not select a production sequence length or batch policy.

## What this freezes—and what it does not

This freezes the selected classifier/tokenizer repository and exact immutable revision, and records the architecture dimensions exposed by its configuration. It does **not** yet freeze or measure an executable inference workload.

Still unresolved:

- Dataset artifact revision and checksum.
- Exact tokenizer implementation/library version and runtime environment.
- Actual tokenization output and token-length distribution for all 872 validation sentences.
- Special-token handling, padding/truncation policy, and chosen maximum sequence length.
- Actual input tensor shapes/dtypes and attention-mask dimensions under the selected batching policy.
- Model runtime/library versions, numeric precision, device/backend, and reproducible inference command.
- Batch size, concurrency, warmup, repetition count, and measurement policy.
- Optical/digital partition and operator/tensor handoff boundaries.
- Accuracy acceptance threshold.
- Controller transaction count, deadlines, latency/jitter budgets, and transaction rate.
- Token-rate, payload-rate, and sustained-duration budgets.

The model configuration's 512 maximum position embeddings is an architectural ceiling; it is **not** a selected sequence-length policy. No tokenization statistics, tensor dimensions, throughput, latency, or energy figures have been measured yet.

Consequently, no sentence count is converted into a token rate, no token rate into a payload bit rate, and no dataset cardinality into a controller deadline. Those require a frozen and instrumented inference path.

## Next derivation sequence

1. Run the committed deterministic tokenization characterization on the pinned 872-example validation split; capture the Parquet checksum and tokenization report.
2. Review the measured token-length distribution and candidate padding shapes; explicitly approve sequence length, padding, and batch policy.
3. Pin the digital inference runtime/device environment.
4. Run the conventional digital reference inference; record actual tensor shapes/dtypes, operator dimensions, predictions, accuracy, runtime, and repeatability.
5. Instrument the workload to count controller operations and streamed payload units.
6. Derive numerical control deadlines/rates and streaming payload rates from measured workload plus an explicit application service target.
7. Review and update the controller contract only after those derivations.

Until those steps are complete, `EIS-CONTROLLER-THROUGHPUT-001` remains `NOT_READY`. No FPGA board, paid runner, cloud solver, or FlexCredits are authorized by this model selection.

## Source references

- GLUE SST-2 task and split information: https://huggingface.co/datasets/stanfordnlp/sst2
- GLUE evaluation and standardized train/dev/unlabeled-test conventions: https://gluebenchmark.com/faq/
- TensorFlow Datasets GLUE catalog (task definition, feature fields, and split counts): https://www.tensorflow.org/datasets/catalog/glue
