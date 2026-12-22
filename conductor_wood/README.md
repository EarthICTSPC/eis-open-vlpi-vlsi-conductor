# EIS Conductor Wood — public synthetic reference

This directory is the first local, single-operator Wood vertical slice. It is deliberately limited to public synthetic data.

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
python -m unittest -v test_runtime.py
```

Expected synthetic behavior:
- Lowering A: ACCEPT.
- Lowering B: INCONCLUSIVE because its required refinement evidence is not evaluated.
- A non-public or unclassified artifact reference is rejected before worker dispatch.
- Worker-provided verdict fields are untrusted and do not affect the Conductor verdict.
- Worker results and Conductor verdicts are recorded as separate append-only SQLite events.

## Scope and nonclaims

The foundation, theorem statements, assumptions, embodiments, identifiers and digests are fabricated test values. The evaluator checks the narrow synthetic bindings represented here; it is not a Lean kernel verifier and does not establish physical correctness. The SQLite ledger is local single-operator storage, not a cryptographic custody ledger, distributed consensus service or closed-tenant security boundary.

Not implemented here: signed MachineVerdictRecord, external trust/revocation registry, nonce protocol, full dependency-closure replay, production worker orchestration, lease recovery, HOTL identity/approval, closed tenancy, private data handling or physical/paid execution.

**Theory once. Engineering many times. Evidence every time.**
