"""Validate synthetic EIS CONDUCTOR policy profiles and evaluate fail-closed fixtures."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
PROFILE_DIR = ROOT / "docs/02-architecture/EIS-CONDUCTOR-POLICY-PROFILE-001"
SCHEMA_PATH = PROFILE_DIR / "policy-profile.schema.json"
FIXTURE_DIR = PROFILE_DIR / "fixtures"


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def validate_profile(profile: dict[str, Any]) -> list[str]:
    schema = load_json(SCHEMA_PATH)
    validator = Draft202012Validator(schema)
    return sorted(error.message for error in validator.iter_errors(profile))


def evaluate_request(profile: dict[str, Any], request: dict[str, str]) -> str:
    """Small deterministic policy oracle for conformance fixtures; not a production engine."""
    federation = profile["federation"]
    if request["peer"] not in federation["trusted_peers"]:
        return "DENY"
    if request["workload_class"] not in profile["workload_governance"]["allowed_workload_classes"]:
        return "DENY"
    if request["destination"] not in profile["jurisdiction"]["allowed_transfer_destinations"]:
        return "DENY"

    encryption = profile["cryptography"]["encryption_in_use"]
    classification = request["data_classification"]
    if classification in encryption["required_for_classifications"]:
        if request.get("encryption_in_use_profile") not in encryption["approved_profiles"]:
            return "DENY"
    elif encryption["mode"] == "required_for_classifications" and not request.get("encryption_in_use_profile"):
        return "REVIEW"

    if federation["remote_execution"] == "deny" and request.get("remote_execution") == "true":
        return "DENY"
    if federation["remote_execution"] == "require_local_approval" and request.get("remote_execution") == "true":
        return "REVIEW"
    return "ALLOW"


def main() -> int:
    failures = 0
    for path in sorted(FIXTURE_DIR.glob("*.json")):
        profile = load_json(path)
        errors = validate_profile(profile)
        if errors:
            failures += 1
            print(f"FAIL {path.name}: {'; '.join(errors)}")
        else:
            print(f"PASS schema {path.name}")

    if failures:
        return 1
    print("PASS all policy profile schema fixtures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
