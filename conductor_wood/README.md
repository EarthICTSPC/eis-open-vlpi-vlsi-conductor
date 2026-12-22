# EIS Conductor Wood — public synthetic reference

This directory is a local, single-operator reference loop. It accepts only public synthetic task graphs.

## Run

From the repository root:

```bash
python -m pip install "jsonschema>=4.0"
python - <<'PY'
import json
from jsonschema import Draft202012Validator
schema = json.load(open("conductor_wood/schema/multi-lowering.schema.json"))
fixture = json.load(open("conductor_wood/fixtures/shared-foundation-two-lowerings.json"))
Draft202012Validator.check_schema(schema)
Draft202012Validator(schema).validate(fixture)
print("schema and fixture: PASS")
PY
cd conductor_wood
python -m unittest discover -v
```

## Runtime path

1. **Task intake** requires a non-empty task ID and passes the PUBLIC_ONLY policy before any worker dispatch or ledger write.
2. **Snapshot** canonicalizes and detaches the submitted graph; its SHA-256 digest and exact canonical JSON bytes are recorded in the ledger.
3. **Worker execution** is optional and receives a detached copy. Its result or exception is recorded as untrusted input; worker verdict claims are ignored.
4. **Machine verdict** is independently evaluated from the immutable in-memory snapshot, once per lowering. Each deterministic record binds task ID, snapshot digest, evaluator version, lowering ID, verdict and reason codes.
5. **Durable local ledger** appends snapshot, untrusted worker result and machine verdict events in SQLite. Events carry payload hashes and a previous-event hash chain; the verifier checks payload integrity, ordering and event hashes.

Expected fixture behavior:
- Lowering A: ACCEPT.
- Lowering B: INCONCLUSIVE because required refinement evidence is not evaluated.
- Non-public or unclassified artifact references are rejected before worker dispatch and before ledger mutation.

## Integrity boundary and nonclaims

SQLite commits events locally and the hash chain detects ordinary payload edits, deletion/reordering and broken links when verified. It is **tamper-evident, not tamper-proof**: an operator with database access can rewrite the database and recompute the chain. There is no signature, external anchor, trusted timestamp, distributed consensus, crash-recovery protocol or cryptographic custody claim.

The snapshot digest binds the complete graph supplied to this evaluator, not independently fetched package bytes or a verified dependency closure. The evaluator is not a Lean kernel verifier and does not prove physical correctness. Worker invocation is a synchronous callback seam, not a sandbox or production worker scheduler. A crash between ledger events can leave an incomplete task; recovery/reconciliation is a later gate.

Not implemented: signed MachineVerdictRecord, external trust/revocation registry, nonce protocol, proof replay, complete dependency impact engine, production lease recovery, HOTL identity/approval, closed tenancy, private data handling or physical/paid execution.

**Theory once. Engineering many times. Evidence every time.**
