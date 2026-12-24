"""G4 specialist-service result binding into the local Conductor ledger.

This is a public synthetic integration harness. It does not dispatch providers,
grant EIS acceptance, or claim distributed/production custody.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping

from jsonschema import Draft202012Validator, FormatChecker

try:
    from .ledger import WoodLedger, canonical_json, sha256_text
except ImportError:  # unittest run from conductor_wood/
    from ledger import WoodLedger, canonical_json, sha256_text

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIDECAR_SCHEMA = json.loads(
    (ROOT / "schema/task/eis-specialist-service-execution.schema.json").read_text()
)
MANIFEST_SCHEMA = json.loads(
    (ROOT / "schema/evidence/eis-artifact-manifest.schema.json").read_text()
)
FORMAT_CHECKER = FormatChecker()

REMOTE_TO_EIS = {
    "submitted": {"submitted"},
    "acknowledged": {"submitted"},
    "working": {"working"},
    "input_required": {"input_required"},
    "completed": {"succeeded"},
    "failed": {"failed"},
    "cancelled": {"cancelled"},
    "expired": {"blocked", "inconclusive"},
    "unknown": {"unknown", "inconclusive"},
}


def _schema_errors(instance: dict[str, Any], schema: dict[str, Any], label: str) -> list[str]:
    validator = Draft202012Validator(schema, format_checker=FORMAT_CHECKER)
    return [f"{label}:{'/'.join(str(p) for p in e.absolute_path)}:{e.message}"
            for e in validator.iter_errors(instance)]


def _input_pairs(inputs: list[dict[str, Any]], id_key: str) -> list[tuple[str, str]]:
    return sorted((str(x.get(id_key, "")), str(x.get("sha256", ""))) for x in inputs)


def _semantic_errors(task: dict[str, Any], binding: dict[str, Any],
                     manifest: dict[str, Any] | None) -> list[str]:
    errors: list[str] = []
    task_id = task.get("task_id")
    if binding.get("idempotency", {}).get("scope") != task_id:
        errors.append("IDEMPOTENCY_SCOPE_MISMATCH")
    if task_id != binding.get("eis_task_id"):
        errors.append("EIS_TASK_ID_MISMATCH")

    mapping = binding.get("status_mapping", {})
    remote_status = binding.get("remote_status")
    attempt_status = mapping.get("attempt_status")
    if mapping.get("remote_status") != remote_status:
        errors.append("REMOTE_STATUS_MAPPING_OBSERVATION_MISMATCH")
    if attempt_status not in REMOTE_TO_EIS.get(remote_status, set()):
        errors.append("REMOTE_STATUS_MAPPING_NOT_PERMITTED")

    attempts = binding.get("attempts", [])
    current_id = binding.get("current_attempt_id")
    current = [a for a in attempts if a.get("attempt_id") == current_id]
    if len(current) != 1:
        errors.append("CURRENT_ATTEMPT_NOT_UNIQUE")
        current_attempt = None
    else:
        current_attempt = current[0]
        if current_attempt.get("service_task_id") != binding.get("service_task_id"):
            errors.append("CURRENT_ATTEMPT_SERVICE_TASK_MISMATCH")
        if current_attempt.get("status") != attempt_status:
            errors.append("CURRENT_ATTEMPT_STATUS_MISMATCH")

    expected_inputs = _input_pairs(task.get("inputs", []), "uri")
    if _input_pairs(binding.get("input_bindings", []), "artifact_id") != expected_inputs:
        errors.append("SIDECAR_INPUT_BINDING_MISMATCH")

    produces = binding.get("capabilities", {}).get("produces_artifacts")
    if produces and manifest is None:
        errors.append("ARTIFACT_MANIFEST_REQUIRED")
    elif not produces and manifest is not None:
        errors.append("UNDECLARED_ARTIFACT_MANIFEST")

    if manifest is not None:
        if manifest.get("eis_task_id") != task_id:
            errors.append("MANIFEST_EIS_TASK_ID_MISMATCH")
        if manifest.get("service_task_id") != binding.get("service_task_id"):
            errors.append("MANIFEST_SERVICE_TASK_ID_MISMATCH")
        if manifest.get("attempt_id") != current_id:
            errors.append("MANIFEST_ATTEMPT_ID_MISMATCH")
        if manifest.get("producer", {}).get("service_id") != binding.get("service_id"):
            errors.append("MANIFEST_PRODUCER_SERVICE_MISMATCH")
        if binding.get("artifact_manifest_ref") != f"manifest:{manifest.get('manifest_id')}":
            errors.append("ARTIFACT_MANIFEST_REFERENCE_MISMATCH")
        if _input_pairs(manifest.get("input_bindings", []), "artifact_id") != expected_inputs:
            errors.append("MANIFEST_INPUT_BINDING_MISMATCH")
        if current_attempt is not None:
            execution = manifest.get("execution", {})
            for field in ("attempt_id", "worker_id", "worker_version"):
                if execution.get(field) != current_attempt.get(field):
                    errors.append(f"MANIFEST_EXECUTION_{field.upper()}_MISMATCH")
    return errors


def _prior_submission(ledger: WoodLedger, task_id: str, binding_id: str) -> list[dict[str, Any]]:
    return [e for e in ledger.task_events(task_id)
            if e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED"
            and e["payload"].get("binding_id") == binding_id]


def _last_validation(ledger: WoodLedger, task_id: str, binding_id: str) -> dict[str, Any] | None:
    rows = [e for e in ledger.task_events(task_id)
            if e["event_type"] == "SPECIALIST_CONTRACT_VALIDATION"
            and e["payload"].get("binding_id") == binding_id]
    return rows[-1]["payload"] if rows else None


def bind_specialist_result(
    task_id: str,
    task_contract: dict[str, Any],
    binding: dict[str, Any],
    manifest: dict[str, Any] | None,
    artifact_bytes: Mapping[str, bytes] | None,
    ledger: WoodLedger,
) -> dict[str, Any]:
    """Validate and append a specialist submission; never issue EIS acceptance."""
    if task_contract.get("task_id") != task_id:
        raise ValueError("TASK_CONTRACT_ID_MISMATCH")

    events = ledger.task_events(task_id)
    snapshots = [e for e in events if e["event_type"] == "TASK_SNAPSHOT_ACCEPTED"]
    if not snapshots:
        raise KeyError("TASK_NOT_FOUND")
    snapshot = json.loads(snapshots[0]["payload"]["snapshot_json"])
    if snapshot.get("specialist_task") != task_contract:
        raise ValueError("TASK_CONTRACT_NOT_BOUND_TO_CANONICAL_SNAPSHOT")

    binding_id = str(binding.get("binding_id", ""))
    if not binding_id:
        raise ValueError("BINDING_ID_REQUIRED")
    submission = {"binding": binding, "manifest": manifest}
    submission_sha = sha256_text(canonical_json(submission))
    idempotency = binding.get("idempotency", {})
    idempotency_material = {
        "task_contract": task_contract,
        "binding": {k: v for k, v in binding.items() if k != "binding_id"},
        "manifest": manifest,
    }
    idempotency_sha = sha256_text(canonical_json(idempotency_material))
    prior = _prior_submission(ledger, task_id, binding_id)
    task_history = ledger.task_events(task_id)
    idem_prior = [e for e in task_history
                  if e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED"
                  and e["payload"].get("idempotency_key") == idempotency.get("key")
                  and e["payload"].get("idempotency_scope") == idempotency.get("scope")]
    if prior and prior[0]["payload"].get("submission_sha256") != submission_sha:
        ledger.append("SPECIALIST_SUBMISSION_REJECTED", task_id, {
            "binding_id": binding_id,
            "submission_sha256": submission_sha,
            "reason_codes": ["BINDING_ID_REUSED_WITH_DIFFERENT_SUBMISSION"],
        })
        return {"status": "REJECTED",
                "reason_codes": ["BINDING_ID_REUSED_WITH_DIFFERENT_SUBMISSION"],
                "eis_acceptance": "NOT_ISSUED"}
    if idem_prior:
        prior_idem_sha = idem_prior[0]["payload"].get("idempotency_sha256")
        if prior_idem_sha != idempotency_sha:
            ledger.append("SPECIALIST_SUBMISSION_REJECTED", task_id, {
                "binding_id": binding_id,
                "idempotency_key": idempotency.get("key"),
                "idempotency_scope": idempotency.get("scope"),
                "submission_sha256": submission_sha,
                "reason_codes": ["IDEMPOTENCY_KEY_REUSED_WITH_DIFFERENT_SUBMISSION"],
            })
            return {"status": "REJECTED",
                    "reason_codes": ["IDEMPOTENCY_KEY_REUSED_WITH_DIFFERENT_SUBMISSION"],
                    "eis_acceptance": "NOT_ISSUED"}
        prior_binding_id = idem_prior[0]["payload"].get("binding_id")
        previous = _last_validation(ledger, task_id, prior_binding_id)
        if previous and previous.get("status") != "INCONCLUSIVE":
            return {**previous, "idempotent_replay": True,
                    "eis_acceptance": "NOT_ISSUED"}
        binding_id = prior_binding_id
        prior = _prior_submission(ledger, task_id, binding_id)
    elif prior:
        previous = _last_validation(ledger, task_id, binding_id)
        if previous and previous.get("status") != "INCONCLUSIVE":
            return {**previous, "idempotent_replay": True,
                    "eis_acceptance": "NOT_ISSUED"}

    if not prior and not idem_prior:
        ledger.append("SPECIALIST_SUBMISSION_RECEIVED", task_id, {
            "binding_id": binding_id,
            "submission_sha256": submission_sha,
            "idempotency_sha256": idempotency_sha,
            "idempotency_key": idempotency.get("key"),
            "idempotency_scope": idempotency.get("scope"),
            "remote_event_sequences": [
                e.get("sequence") for e in binding.get("events", [])
            ],
            "remote_event_ids": [e.get("event_id") for e in binding.get("events", [])],
        })

    errors = _schema_errors(binding, SIDECAR_SCHEMA, "SIDECAR")
    if manifest is not None:
        errors.extend(_schema_errors(manifest, MANIFEST_SCHEMA, "MANIFEST"))
    # Do not traverse malformed untrusted structures after schema failure.
    if not errors:
        errors.extend(_semantic_errors(task_contract, binding, manifest))

    custody_checks = []
    missing_artifacts = []
    if not errors and manifest is not None:
        supplied = artifact_bytes or {}
        for artifact in manifest.get("artifacts", []):
            artifact_id = artifact["artifact_id"]
            data = supplied.get(artifact_id)
            if data is None:
                missing_artifacts.append(artifact_id)
                custody_checks.append({"artifact_id": artifact_id, "status": "NOT_AVAILABLE"})
                continue
            actual_sha = hashlib.sha256(data).hexdigest()
            actual_size = len(data)
            passed = actual_sha == artifact.get("sha256") and actual_size == artifact.get("size_bytes")
            custody_checks.append({
                "artifact_id": artifact_id,
                "status": "PASS" if passed else "FAIL",
                "declared_sha256": artifact.get("sha256"),
                "observed_sha256": actual_sha,
                "declared_size_bytes": artifact.get("size_bytes"),
                "observed_size_bytes": actual_size,
            })
            if not passed:
                errors.append("ARTIFACT_BYTES_DIGEST_OR_SIZE_MISMATCH")

    if errors:
        status = "REJECTED"
        reason_codes = sorted(set(errors))
    elif missing_artifacts:
        status = "INCONCLUSIVE"
        reason_codes = ["ARTIFACT_BYTES_NOT_AVAILABLE_FOR_INDEPENDENT_VERIFICATION"]
    else:
        status = "VALIDATED_FOR_EXAMINATION"
        reason_codes = []

    record = {
        "binding_id": binding_id,
        "submission_sha256": submission_sha,
        "status": status,
        "reason_codes": reason_codes,
        "remote_status": binding.get("remote_status"),
        "eis_attempt_status": binding.get("status_mapping", {}).get("attempt_status"),
        "current_attempt_id": binding.get("current_attempt_id"),
        "service_task_id": binding.get("service_task_id"),
        "remote_event_sequences": [e.get("sequence") for e in binding.get("events", [])],
        "custody_checks": custody_checks,
        "eis_acceptance": "NOT_ISSUED",
    }
    ledger.append("SPECIALIST_CONTRACT_VALIDATION", task_id, record)
    if manifest is not None:
        ledger.append("SPECIALIST_ARTIFACT_CUSTODY", task_id, {
            "binding_id": binding_id,
            "manifest_id": manifest.get("manifest_id"),
            "checks": custody_checks,
            "status": ("REJECTED" if any(x["status"] == "FAIL" for x in custody_checks)
                       else "INCONCLUSIVE" if missing_artifacts else "VERIFIED"),
        })
    result = dict(record)
    result["idempotent_replay"] = False
    return result
