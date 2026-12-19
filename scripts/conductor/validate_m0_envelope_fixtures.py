#!/usr/bin/env python3
"""Validate M0 envelope fixtures against the Draft 2020-12 contract bundle."""
from pathlib import Path
import json
import sys

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "research/architecture/schemas/eis-conductor-envelope-contracts-1.0.0.schema.json"
FIXTURE_DIR = ROOT / "research/architecture/fixtures"

EXPECTED = {
    "task-valid.json": True,
    "task-invalid-unknown-property.json": False,
    "result-valid.json": True,
    "result-invalid-missing-nonce.json": False,
    "event-valid.json": True,
    "event-invalid-sequence-zero.json": False,
    "artifact-ref-valid.json": True,
    "artifact-ref-invalid-sha256.json": False,
    "custody-receipt-valid.json": True,
    "custody-receipt-invalid-missing-verifier.json": False,
    "verifier-report-valid.json": True,
    "verifier-report-invalid-empty-obligations.json": False,
    "hotl-decision-valid.json": True,
    "hotl-decision-invalid-expiry-format.json": False,
}


def main() -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    failures = []
    for filename, expected_valid in EXPECTED.items():
        path = FIXTURE_DIR / filename
        instance = json.loads(path.read_text(encoding="utf-8"))
        errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path))
        observed_valid = not errors
        status = "PASS" if observed_valid == expected_valid else "FAIL"
        print(f"{status} {filename}: expected={'valid' if expected_valid else 'invalid'} observed={'valid' if observed_valid else 'invalid'}")
        if observed_valid != expected_valid:
            for error in errors[:5]:
                print(f"  {list(error.absolute_path)}: {error.message}")
            failures.append(filename)
    if failures:
        print("M0 structural fixture validation failed: " + ", ".join(failures), file=sys.stderr)
        return 1
    print(f"Validated {len(EXPECTED)} fixtures with jsonschema Draft 2020-12 and format checking enabled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
