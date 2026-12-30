# MCP Engineering Evidence — Reference Examples

This directory contains synthetic JSON examples for the EIS MCP Engineering Evidence & Independent Examination Pattern.

## Files

- `assignment.example.json` — bounded task, permitted capabilities, prohibited actions and acceptance criteria.
- `submission.example.json` — submitting identity, artifact manifest, source provenance, environment, method, claims and limitations.
- `examination.example.json` — reproduction status, examiner findings, recommendation and separate acceptance decision.

The discussion draft is [EIS-MCP-ENGINEERING-EVIDENCE-PATTERN-001](../../docs/community/EIS-MCP-ENGINEERING-EVIDENCE-PATTERN-001.md). The shared schema is [eis-mcp-engineering-evidence-record.schema.json](../../schema/community/eis-mcp-engineering-evidence-record.schema.json).

## Important limitations

These records are synthetic schema examples. The digest strings are placeholders and do not correspond to actual artifact bytes. They must not be interpreted as test evidence, successful reproduction, engineering qualification or acceptance.

A real implementation must:
1. validate each record against the JSON Schema;
2. recompute artifact SHA-256 and byte counts from actual bytes;
3. verify assignment/submission/examination references across records;
4. enforce identity and permissions outside the schema;
5. preserve immutable records and correction history;
6. keep examiner recommendation separate from acceptance authority.

## Minimal local validation

With Python and `jsonschema` installed:

```python
import json
from pathlib import Path
from jsonschema import Draft202012Validator

schema = json.loads(Path(
    "schema/community/eis-mcp-engineering-evidence-record.schema.json"
).read_text())

validator = Draft202012Validator(schema)
for path in Path("examples/mcp-engineering-evidence").glob("*.example.json"):
    record = json.loads(path.read_text())
    errors = sorted(validator.iter_errors(record), key=lambda e: list(e.path))
    if errors:
        raise SystemExit(f"{path}: " + "; ".join(e.message for e in errors))
    print(f"SCHEMA_VALID: {path}")
```

Schema validation is only a structural check. It does not execute the workflow, verify hashes, establish independence or prove engineering correctness.
