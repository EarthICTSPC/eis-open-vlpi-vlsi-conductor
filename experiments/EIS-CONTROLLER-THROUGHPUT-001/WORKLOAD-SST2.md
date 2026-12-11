# EIS-SST2-CONTROLLER-WORKLOAD-001

**Version:** 0.1.0  
**Disposition:** SST-2 selected; task semantics frozen; executable inference profile and controller budgets remain incomplete.

## Frozen workload definition

The first selected application workload is GLUE SST-2: English, sentence-level, binary sentiment classification over movie-review sentences. Label mapping is `0 = negative`, `1 = positive`. The task metric is accuracy.

The canonical split cardinalities recorded in this profile are:

| Split | Examples | Use |
|---|---:|---|
| Train | 67,349 | Model training / calibration if required |
| Validation | 872 | Initial labeled evaluation set |
| Test | 1,821 | Benchmark submission/evaluation only; labels are hidden in the published dataset |

The data fields are `idx`, `sentence`, and `label`.

## What this freezes—and what it does not

This freezes the application task and dataset split identity at the descriptive level. It does **not** freeze an executable model or a controller performance budget.

Still unresolved: immutable dataset revision/checksum, tokenizer and revision, maximum token length and truncation/padding policy, model architecture/revision, optical/digital partition, inference batch size, concurrency, accuracy threshold, and runtime measurement policy.

Consequently, no sentence count is converted into a token rate, no token rate into a payload bit rate, and no dataset cardinality into a controller deadline. Those would require the actual model, tokenizer, and execution path.

## Next derivation sequence

1. Pin the canonical SST-2 dataset artifact and its checksum.
2. Select and pin the SST-2 model/tokenizer pair to be evaluated.
3. Freeze tokenization, sequence-length, batching, and concurrency policies.
4. Instrument one complete inference path and count controller operations and streamed payload units.
5. Derive numerical control deadlines/rates and streaming payload rates from that measured workload, with an explicit application service target.
6. Update the controller contract only after review of those derivations.

Until those steps are complete, `EIS-CONTROLLER-THROUGHPUT-001` remains `NOT_READY`. No FPGA board, paid runner, cloud solver, or FlexCredits are authorized by this workload selection.

## Source references

- GLUE SST-2 task and split information: https://huggingface.co/datasets/stanfordnlp/sst2
- GLUE evaluation and standardized train/dev/unlabeled-test conventions: https://gluebenchmark.com/faq/
- TensorFlow Datasets GLUE catalog (task definition, feature fields, and split counts): https://www.tensorflow.org/datasets/catalog/glue
