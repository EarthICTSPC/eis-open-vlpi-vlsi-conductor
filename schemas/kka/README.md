# KKA Task / Result envelopes

These Draft 2020-12 schemas implement the envelope boundary defined by
`research/workloads/EIS-KKA-VRT-OPERATOR-CONTRACT-001.md`.

## Files

- `task-envelope.schema.json`: immutable request, provenance, artifact custody, scope, and authorization.
- `result-envelope.schema.json`: execution status, scoped gate disposition, output artifacts, operator dispositions, and tagged metrics.
- `scripts/kka_contract/validate_envelopes.py`: schema, cross-envelope, artifact SHA-256, evidence-reference, and deterministic gate validator.
- `examples/kka/task.pending.example.json` and `result.pending.example.json`: valid example of a not-yet-authorized, not-yet-run G1 request/result.

## Local validation

Install the pinned validator dependency:

```sh
python -m pip install jsonschema==4.23.0
```

Run:

```sh
python scripts/kka_contract/validate_envelopes.py \
  --task examples/kka/task.pending.example.json \
  --result examples/kka/result.pending.example.json \
  --artifact-root .
```

The example should validate structurally and produce `INCONCLUSIVE`. It intentionally contains no dataset, checkpoint, trace, or measurement bytes.

## Gate semantics

- Execution status and gate disposition are separate fields. A task can be `COMPLETED` while its engineering gate remains `INCONCLUSIVE`.
- `NOT_RUN` is not a failure and does not imply `REJECT`.
- `REJECT` is reserved for established violations such as unauthorized execution, hash mismatch, unsupported `MEASURED` claims, or electronic SoftMax observed inside the claimed KKA path.
- `ACCEPT` is scoped to the requested gate. A G1 trace acceptance is not a G2 operator or workload acceptance.
- `VERIFIED` means the validator has read a local file and matched its SHA-256 digest. A syntactically valid digest, URL, filename, or expected byte count is not custody proof.
- Artifact paths are resolved beneath `--artifact-root`; path traversal is rejected.
- Rights-clearance and runtime-authorization references must resolve to verified artifacts before an execution can pass its gate.

## Limits

The validator does not download files, inspect remote URLs, launch VRT, execute GPU workloads, calculate image-quality metrics, verify legal rights independently, or authorize spending. Those are external evidence and authorization obligations. This PR adds schemas and synthetic validation only.
