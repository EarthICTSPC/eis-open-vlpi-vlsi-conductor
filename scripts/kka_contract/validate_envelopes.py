"""Validate EIS KKA Task/Result envelopes and compute a deterministic gate.

This tool validates metadata and locally staged artifact custody only. It never
downloads inputs, launches VRT, runs GPU work, or authorizes external spend.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[2]
TASK_SCHEMA = ROOT / "schemas/kka/task-envelope.schema.json"
RESULT_SCHEMA = ROOT / "schemas/kka/result-envelope.schema.json"


class EnvelopeError(ValueError):
    pass


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise EnvelopeError(f"{path}: top-level JSON value must be an object")
    return value


def validate_schema(instance: dict[str, Any], schema_path: Path, label: str) -> None:
    schema = load_json(schema_path)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        details = "; ".join(
            f"{label}{''.join(f'[{part!r}]' for part in error.absolute_path)}: {error.message}"
            for error in errors
        )
        raise EnvelopeError(details)


def _safe_artifact_path(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    base = root.resolve()
    if candidate != base and base not in candidate.parents:
        raise EnvelopeError(f"artifact path escapes artifact root: {relative}")
    if not candidate.is_file():
        raise EnvelopeError(f"artifact file is missing: {relative}")
    return candidate


def verify_file(root: Path, relative: str, expected_sha256: str) -> None:
    path = _safe_artifact_path(root, relative)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected_sha256:
        raise EnvelopeError(f"SHA-256 mismatch for {relative}: expected {expected_sha256}, got {digest}")


def _artifact_index(result: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["artifact_id"]: item for item in result["artifacts"]}


def _verify_custody(task: dict[str, Any], result: dict[str, Any], artifact_root: Path) -> set[str]:
    verified: set[str] = set()
    for item in task["artifacts"]:
        if item["custody_state"] == "VERIFIED":
            verify_file(artifact_root, item["path"], item["sha256"])
            verified.add(item["artifact_id"])
    for item in result["artifacts"]:
        if item["verification_state"] == "VERIFIED":
            if not item.get("path"):
                raise EnvelopeError(f"verified Result artifact lacks a local path: {item['artifact_id']}")
            verify_file(artifact_root, item["path"], item["sha256"])
            verified.add(item["artifact_id"])
    return verified


def compute_gate(task: dict[str, Any], result: dict[str, Any], verified_ids: set[str]) -> tuple[str, list[str]]:
    reasons: list[str] = []
    execution = result["execution"]
    auth = task["authorization"]

    if task["task_id"] != result["task_id"]:
        raise EnvelopeError("Task and Result task_id values do not match")
    if result["gate"]["scope"] != task["requested_scope"]:
        raise EnvelopeError("Task requested_scope and Result gate.scope do not match")
    if execution["runtime_authorized"] != auth["runtime_execution_authorized"]:
        raise EnvelopeError("Task and Result runtime authorization declarations do not match")
    if task["source"]["commit"] != task["workload"]["vrt_commit"]:
        raise EnvelopeError("Task source commit does not match pinned workload VRT commit")
    task_artifact_ids = [item["artifact_id"] for item in task["artifacts"]]
    result_artifact_ids = [item["artifact_id"] for item in result["artifacts"]]
    if len(task_artifact_ids) != len(set(task_artifact_ids)):
        raise EnvelopeError("duplicate Task artifact_id")
    if len(result_artifact_ids) != len(set(result_artifact_ids)):
        raise EnvelopeError("duplicate Result artifact_id")

    attempted = execution["status"] != "NOT_RUN"
    if attempted and not auth["runtime_execution_authorized"]:
        return "REJECT", ["UNAUTHORIZED_EXECUTION_ATTEMPT"]
    if attempted and execution["source_commit"] != task["source"]["commit"]:
        return "REJECT", ["SOURCE_COMMIT_MISMATCH"]
    auth_ref = auth["runtime_authorization_evidence_ref"]
    if attempted and auth["runtime_execution_authorized"] and (not auth_ref or auth_ref not in verified_ids):
        return "REJECT", ["RUNTIME_AUTHORIZATION_EVIDENCE_MISSING"]
    if not attempted and auth["runtime_execution_authorized"] and (not auth_ref or auth_ref not in verified_ids):
        # Authorization may be staged before execution; lack of evidence keeps the gate inconclusive.
        pass

    for metric_name, metric in result["metrics"].items():
        if metric["epistemic_tag"] == "MEASURED":
            ref = metric["evidence_ref"]
            if not ref or ref not in verified_ids:
                return "REJECT", [f"MEASURED_WITHOUT_VERIFIED_ARTIFACT:{metric_name}"]

    softmax = result["operator_path"]["softmax_policy"]
    if softmax["observed_in_kka_path"] is True:
        return "REJECT", ["ELECTRONIC_SOFTMAX_OBSERVED_IN_KKA_PATH"]

    scope = result["gate"]["scope"]
    if scope == "contract_integrity":
        return "ACCEPT", ["SCHEMA_AND_CROSS_ENVELOPE_VALIDATION_PASSED"]

    if not attempted or execution["status"] != "COMPLETED":
        reasons.append("REFERENCE_EXECUTION_NOT_COMPLETED")
    if not auth["runtime_execution_authorized"]:
        reasons.append("RUNTIME_NOT_AUTHORIZED")
    uncleared = [entry["asset"] for entry in auth["rights"] if entry["status"] not in ("CLEARED", "NOT_APPLICABLE")]
    missing_rights_evidence = [entry["asset"] for entry in auth["rights"] if entry["status"] == "CLEARED" and (not entry["evidence_ref"] or entry["evidence_ref"] not in verified_ids)]
    pending_inputs = [item["artifact_id"] for item in task["artifacts"] if item["custody_state"] != "VERIFIED"]
    if attempted and uncleared:
        return "REJECT", ["RIGHTS_NOT_CLEARED:" + ",".join(sorted(uncleared))]
    if attempted and missing_rights_evidence:
        return "REJECT", ["RIGHTS_CLEARANCE_EVIDENCE_MISSING:" + ",".join(sorted(missing_rights_evidence))]
    if attempted and pending_inputs:
        return "REJECT", ["INPUT_CUSTODY_INCOMPLETE:" + ",".join(sorted(pending_inputs))]
    if uncleared:
        reasons.append("RIGHTS_NOT_CLEARED:" + ",".join(sorted(uncleared)))
    if missing_rights_evidence:
        reasons.append("RIGHTS_CLEARANCE_EVIDENCE_MISSING:" + ",".join(sorted(missing_rights_evidence)))
    if pending_inputs:
        reasons.append("INPUT_CUSTODY_INCOMPLETE:" + ",".join(sorted(pending_inputs)))
    if auth["runtime_execution_authorized"] and (not auth_ref or auth_ref not in verified_ids):
        reasons.append("RUNTIME_AUTHORIZATION_EVIDENCE_PENDING")
    if scope in ("g1_trace", "g2_operator", "workload"):
        trace_outputs = [
            item for item in result["artifacts"]
            if item["kind"] == "TRACE" and item["verification_state"] == "VERIFIED"
        ]
        if not trace_outputs:
            reasons.append("VERIFIED_G1_TRACE_MISSING")

    if scope in ("g2_operator", "workload"):
        required_ops = {"qkv_self", "qkv_mut", "qk_scale", "relative_position_bias", "shifted_window_mask", "softmax", "weighted_v", "mutual_cross_half_1", "mutual_cross_half_2", "concat", "out_proj", "normalization", "residual", "mlp_geglu", "window_partition"}
        present_ops = {op["operation_id"] for op in result["operator_path"]["operations"]}
        missing_ops = required_ops - present_ops
        if missing_ops:
            reasons.append("OPERATOR_INVENTORY_INCOMPLETE:" + ",".join(sorted(missing_ops)))
        false_measured_ops = [op["operation_id"] for op in result["operator_path"]["operations"] if op["epistemic_tag"] == "MEASURED" and (not op["evidence_ref"] or op["evidence_ref"] not in verified_ids)]
        if false_measured_ops:
            return "REJECT", ["MEASURED_OPERATION_WITHOUT_VERIFIED_ARTIFACT:" + ",".join(sorted(false_measured_ops))]
        audit_ref = softmax["audit_evidence_ref"]
        if not audit_ref or audit_ref not in verified_ids or softmax["observed_in_kka_path"] is not False:
            reasons.append("SOFTMAX_BOUNDARY_AUDIT_INCOMPLETE")
        unresolved_ops = [op["operation_id"] for op in result["operator_path"]["operations"] if op["disposition"] == "UNRESOLVED"]
        if unresolved_ops:
            reasons.append("OPERATOR_DISPOSITIONS_UNRESOLVED:" + ",".join(sorted(unresolved_ops)))
        comparisons = [item for item in result["artifacts"] if item["kind"] == "COMPARISON" and item["verification_state"] == "VERIFIED"]
        if not comparisons:
            reasons.append("OPERATOR_COMPARISON_ARTIFACT_MISSING")
        if result["unresolved_obligations"]:
            reasons.append("UNRESOLVED_OBLIGATIONS_REMAIN")

    if scope == "workload":
        for name in ("PSNR", "SSIM", "LPIPS"):
            metric = result["metrics"][name]
            if metric["value"] is None or metric["epistemic_tag"] not in ("MEASURED", "DERIVED") or not metric["evidence_ref"] or metric["evidence_ref"] not in verified_ids:
                reasons.append(f"WORKLOAD_METRIC_INCOMPLETE:{name}")
        for name in ("latency", "energy"):
            metric = result["metrics"][name]
            if metric["value"] is None or metric["epistemic_tag"] != "MEASURED" or not metric["evidence_ref"] or metric["evidence_ref"] not in verified_ids or not metric.get("boundary") or not metric.get("method_ref"):
                reasons.append(f"SYSTEM_METRIC_INCOMPLETE:{name}")
        co2e = result["metrics"]["operational_co2e"]
        if co2e["value"] is None or co2e["epistemic_tag"] not in ("MEASURED", "DERIVED") or not co2e["evidence_ref"] or co2e["evidence_ref"] not in verified_ids or not co2e.get("boundary") or not co2e.get("method_ref"):
            reasons.append("SYSTEM_METRIC_INCOMPLETE:operational_co2e")
        if result["unresolved_obligations"]:
            reasons.append("UNRESOLVED_OBLIGATIONS_REMAIN")

    return ("INCONCLUSIVE", sorted(set(reasons))) if reasons else ("ACCEPT", ["SCOPED_EVIDENCE_GATE_PASSED"])


def validate_pair(task: dict[str, Any], result: dict[str, Any], artifact_root: Path) -> tuple[str, list[str]]:
    validate_schema(task, TASK_SCHEMA, "task")
    validate_schema(result, RESULT_SCHEMA, "result")
    verified_ids = _verify_custody(task, result, artifact_root)

    output_ids = {item["artifact_id"] for item in result["artifacts"]}
    for metric_name, metric in result["metrics"].items():
        ref = metric["evidence_ref"]
        if ref is not None and ref not in output_ids:
            raise EnvelopeError(f"metric {metric_name} references unknown Result artifact {ref}")
    audit_ref = result["operator_path"]["softmax_policy"]["audit_evidence_ref"]
    if audit_ref is not None and audit_ref not in output_ids:
        raise EnvelopeError(f"SoftMax audit references unknown Result artifact {audit_ref}")
    for operation in result["operator_path"]["operations"]:
        ref = operation["evidence_ref"]
        if ref is not None and ref not in output_ids:
            raise EnvelopeError(f"operation {operation['operation_id']} references unknown Result artifact {ref}")

    computed, reasons = compute_gate(task, result, verified_ids)
    declared = result["gate"]["disposition"]
    if declared != computed:
        raise EnvelopeError(f"declared gate {declared} does not match deterministic gate {computed}; reasons={reasons}")
    if sorted(result["gate"]["reason_codes"]) != sorted(reasons):
        raise EnvelopeError(f"declared reason_codes do not match deterministic reasons {reasons}")
    return computed, reasons


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True, type=Path)
    parser.add_argument("--result", required=True, type=Path)
    parser.add_argument("--artifact-root", type=Path, default=Path("."))
    args = parser.parse_args()
    try:
        task = load_json(args.task)
        result = load_json(args.result)
        disposition, reasons = validate_pair(task, result, args.artifact_root)
    except (OSError, json.JSONDecodeError, EnvelopeError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, sort_keys=True))
        return 2
    print(json.dumps({"valid": True, "disposition": disposition, "reason_codes": reasons}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
