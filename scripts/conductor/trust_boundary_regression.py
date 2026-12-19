"""Synthetic regression policy only; not a production trust verifier."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "research/architecture/trust-boundary-regression-001.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())

def validate_shape(value: dict[str, Any]) -> list[str]:
    errors = sorted(VALIDATOR.iter_errors(value), key=lambda e: (list(e.absolute_path), e.message))
    return [f"{'.'.join(map(str, e.absolute_path))}: {e.message}" for e in errors]

def evaluate_snapshot(snapshot: dict[str, Any], *, expected_identity: dict[str, str], expected_bindings: list[tuple[str, str]], required_checks: set[str]) -> dict[str, Any]:
    """Evaluate synthetic adapter fixtures against caller-supplied authoritative expectations."""
    errors = validate_shape(snapshot)
    if errors:
        return {"verdict":"REJECT","reason_codes":["SCHEMA_VIOLATION"],"schema_errors":errors}
    identity_fields = ("task_id","attempt_id","nonce_id","contract_digest")
    if any(snapshot[field] != expected_identity.get(field) for field in identity_fields):
        return {"verdict":"REJECT","reason_codes":["ATTEMPT_BINDING_MISMATCH"]}
    actual = [(item["role"], item["digest"]) for item in snapshot["inputs"]]
    if len(actual) != len(set(actual)):
        return {"verdict":"REJECT","reason_codes":["DUPLICATE_INPUT_BINDING"]}
    if set(actual) != set(expected_bindings) or len(actual) != len(expected_bindings):
        return {"verdict":"REJECT","reason_codes":["INPUT_BINDING_MISMATCH"]}
    by_id = {}
    for record in snapshot["checks"]:
        if record["check_id"] in by_id:
            return {"verdict":"REJECT","reason_codes":["DUPLICATE_CHECK_RECORD"]}
        by_id[record["check_id"]] = record
    if set(by_id) != required_checks:
        return {"verdict":"INCONCLUSIVE","reason_codes":["CHECK_SET_INCOMPLETE"]}
    failed = sorted(k for k,v in by_id.items() if v["status"] == "FAIL")
    if failed:
        return {"verdict":"REJECT","reason_codes":["MANDATORY_CHECK_FAILED"],"failed_checks":failed}
    unavailable = sorted(k for k,v in by_id.items() if v["status"] in {"UNAVAILABLE","NOT_RUN"})
    if unavailable:
        return {"verdict":"INCONCLUSIVE","reason_codes":["EVIDENCE_UNAVAILABLE"],"unavailable_checks":unavailable}
    return {"verdict":"ACCEPT","reason_codes":["ALL_REQUIRED_SYNTHETIC_CHECKS_PASS"],
            "evidence_snapshot":{"task_id":snapshot["task_id"],"attempt_id":snapshot["attempt_id"],
            "nonce_id":snapshot["nonce_id"],"contract_digest":snapshot["contract_digest"],
            "policy_digest":snapshot["policy_digest"],"ledger_sequence":snapshot["ledger_sequence"]}}

def evaluate_progress(machine_verdict: str, hotl: dict[str, Any], *, scope: str, evidence_digest: str, now_sequence: int) -> bool:
    """Synthetic HOTL predicate only; it does not authenticate or authorize a human."""
    required = {"status","scope","evidence_digest","expiry_sequence"}
    if machine_verdict != "ACCEPT" or not isinstance(hotl,dict) or not required.issubset(hotl):
        return False
    return (hotl["status"] == "APPROVED" and hotl["scope"] == scope
            and hotl["evidence_digest"] == evidence_digest
            and isinstance(hotl["expiry_sequence"],int) and now_sequence <= hotl["expiry_sequence"])
