#!/usr/bin/env python3
"""Validate EIS agent task/result schema known-answer fixtures."""
from pathlib import Path
import json
import sys

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "architecture" / "agents"
CASES = [
    ("schema/EIS-AGENT-TASK-001.schema.json", "fixtures/task-valid-minimal.json", True),
    ("schema/EIS-AGENT-TASK-001.schema.json", "fixtures/task-invalid-missing-authorization.json", False),
    ("schema/EIS-AGENT-RESULT-001.schema.json", "fixtures/result-valid-success.json", True),
    ("schema/EIS-AGENT-RESULT-001.schema.json", "fixtures/result-invalid-success-with-failure.json", False),
    ("schema/EIS-AGENT-TASK-001.schema.json", "fixtures/task-kka-g1-pending.json", True),
    ("schema/EIS-AGENT-RESULT-001.schema.json", "fixtures/result-kka-g1-pending.json", True),
    ("schema/EIS-AGENT-RESULT-001.schema.json", "fixtures/result-kka-g1-custody-receipts-valid.json", True),
    ("schema/EIS-AGENT-RESULT-001.schema.json", "fixtures/result-kka-g1-custody-receipts-invalid.json", False),
]


def load(path: Path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def main() -> int:
    failures = 0
    for schema_name, fixture_name, expected_valid in CASES:
        schema = load(BASE / schema_name)
        instance = load(BASE / fixture_name)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.path))
        actual_valid = not errors
        passed = actual_valid == expected_valid
        print(f"{'PASS' if passed else 'FAIL'} {fixture_name}: expected_valid={expected_valid}, actual_valid={actual_valid}")
        if not passed:
            failures += 1
            for error in errors:
                print(f"  - {'/'.join(map(str, error.path))}: {error.message}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
