"""Deterministic EIS agent-result acceptance gate.

This module is intentionally vendor/model agnostic and uses only Python's
standard library. It evaluates evidence; it never trusts worker self-acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

from eis_task_input_custody import evaluate_task_input_custody, validate_custody_receipts

EXPECTED_THEOREM_HEADER = (
    "theorem nodup_append_singleton {α : Type} [DecidableEq α] "
    "{xs : List α} {x : α} (hxs : xs.Nodup) (hfresh : x ∉ xs) : "
    "(xs ++ [x]).Nodup"
)
REQUIRED_RESULT_FIELDS = {
    "task_id", "attempt_id", "worker_id", "worker_version", "status",
    "outputs", "evidence", "provenance", "assumptions", "uncertainties",
    "resource_usage", "unresolved_obligations",
}
REQUIRED_PROVENANCE_FIELDS = {"input_hashes", "source_revisions", "environment"}
ALLOWED_LEAN_KERNEL_AXIOMS = {"propext", "Quot.sound"}
TASK_CONTRACTS = {
    "formal_methods": ("EIS-LEAN-TOKEN-UNIQUENESS", "0.1.0"),
    "workload_software": ("EIS-WORKLOAD-SOFTWARE-ACCEPTANCE", "0.1.0"),
}
KKA_TASK_CONTRACT = ("EIS-VRT-REDS4-KKA-OPERATOR", "0.1.0")
REQUIRED_EVIDENCE_FIELDS = {
    "evidence_id", "evidence_type", "claim", "classification", "source",
    "artifact", "tool", "input_hashes", "timestamp", "limitations",
}


def _canonical_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def theorem_type_sha256() -> str:
    return _canonical_hash(" ".join(EXPECTED_THEOREM_HEADER.split()))


def _extract_theorem_header(source: str) -> str | None:
    match = re.search(
        r"\btheorem\s+nodup_append_singleton\b(?P<header>.*?)\s*:=\s*by",
        source,
        flags=re.DOTALL,
    )
    if not match:
        return None
    return " ".join(("theorem nodup_append_singleton " + match.group("header")).split())


def _load_artifacts(result: dict[str, Any], root: Path):
    artifacts: dict[str, Path] = {}
    outputs = result.get("outputs")
    if not isinstance(outputs, list):
        return None, "outputs must be an array"
    for item in outputs:
        if not isinstance(item, dict):
            return None, "output entry must be an object"
        role, uri, expected, media_type = item.get("role"), item.get("uri"), item.get("sha256"), item.get("media_type")
        if not all(isinstance(v, str) and v for v in (role, uri, expected, media_type)):
            return None, "every output requires role, relative uri, media_type, and sha256"
        if role in artifacts:
            return None, f"duplicate output role: {role}"
        candidate = (root / uri).resolve()
        if root.resolve() not in candidate.parents and candidate != root.resolve():
            return None, f"artifact path escapes root: {uri}"
        if not candidate.is_file():
            return None, f"artifact is missing: {uri}"
        actual = hashlib.sha256(candidate.read_bytes()).hexdigest()
        if actual.lower() != expected.lower():
            return None, f"artifact digest mismatch: {role}"
        artifacts[role] = candidate
    return artifacts, None


def _json_artifact(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _required_envelope_error(task: dict[str, Any], result: dict[str, Any]) -> str | None:
    missing = REQUIRED_RESULT_FIELDS - result.keys()
    if missing:
        return "result missing required fields: " + ", ".join(sorted(missing))
    if result.get("task_id") != task.get("task_id"):
        return "task_id mismatch"
    if result.get("worker_id") != task.get("assigned_worker"):
        return "worker identity does not match task assignment"
    agent_type = task.get("agent_type")
    if agent_type not in TASK_CONTRACTS:
        return "no versioned contract is registered for this agent_type"
    expected_contract = TASK_CONTRACTS[agent_type]
    actual_contract = (task.get("contract_id"), task.get("contract_version"))
    allowed_contracts = {expected_contract}
    if agent_type == "workload_software":
        allowed_contracts.add(KKA_TASK_CONTRACT)
    if actual_contract not in allowed_contracts:
        return "stale or mismatched contract_id/contract_version"
    evidence = result.get("evidence")
    if not isinstance(evidence, list):
        return "evidence must be an array"
    for item in evidence:
        if not isinstance(item, dict) or not REQUIRED_EVIDENCE_FIELDS.issubset(item):
            return "evidence record is missing required EIS result-envelope fields"
    if result.get("status") != "SUCCEEDED":
        return None
    provenance = result.get("provenance")
    if not isinstance(provenance, dict) or not REQUIRED_PROVENANCE_FIELDS.issubset(provenance):
        return "result provenance is incomplete"
    environment = provenance.get("environment")
    if not isinstance(environment, dict):
        return "provenance.environment must be an object"
    usage = result.get("resource_usage")
    if not isinstance(usage, dict) or not {"elapsed_time", "compute", "memory", "cost"}.issubset(usage):
        return "resource_usage is incomplete"
    if environment.get("worker_kind") == "llm":
        common = {"compute_profile", "model_id", "model_license", "prompt_sha256"}
        if not common.issubset(environment) or not all(environment.get(key) for key in common):
            return "LLM worker provenance requires compute_profile, model_id, model_license, and prompt_sha256"
        if not re.fullmatch(r"[0-9a-fA-F]{64}", str(environment.get("prompt_sha256", ""))):
            return "LLM prompt_sha256 must be a SHA-256 digest"
        profile = environment.get("compute_profile")
        if profile == "local_open_weights":
            if not re.fullmatch(r"[0-9a-fA-F]{64}", str(environment.get("model_weight_sha256", ""))):
                return "local open-weight workers require model_weight_sha256"
        elif profile in {"remote_low_cost", "remote_frontier"}:
            if not environment.get("provider") or not environment.get("model_version"):
                return "remote model workers must record provider and model_version"
        else:
            return "unsupported LLM compute_profile"
        other = usage.get("other", {})
        for metric in ("energy_joules_estimate", "bytes_transferred"):
            item = other.get(metric) if isinstance(other, dict) else None
            if not isinstance(item, dict) or "value" not in item or not item.get("unit"):
                return f"LLM worker resource_usage.other.{metric} is required with units"
    if not isinstance(result.get("assumptions"), list):
        return "assumptions must be an array"
    if not isinstance(result.get("uncertainties"), list):
        return "uncertainties must be an array"
    if not isinstance(result.get("unresolved_obligations"), list):
        return "unresolved_obligations must be an array"
    return None


def _formal_methods(task, result, artifacts, ci):
    required = {"lean_build_log", "lean_axiom_audit", "lean_source"}
    missing = required - artifacts.keys()
    if missing:
        return "INCONCLUSIVE", "missing Lean evidence artifacts: " + ", ".join(sorted(missing))
    if not isinstance(ci, dict) or not ci.get("run_id") or not ci.get("commit_sha"):
        return "INCONCLUSIVE", "independent CI attestation is missing"
    if ci.get("commit_sha") != task.get("declared_commit"):
        return "REJECT", "CI attestation commit does not match declared task commit"
    if ci.get("conclusion") != "success":
        return "REJECT", "Lean CI is not green for the declared commit"

    evidence_types = {item.get("evidence_type") for item in result.get("evidence", [])}
    if not {"lean_build", "axiom_check", "ci_run"}.issubset(evidence_types):
        return "REJECT", "Formal Methods result lacks required build, axiom, or CI evidence types"

    build_log = artifacts["lean_build_log"].read_text(encoding="utf-8", errors="replace")
    if re.search(r"(?im)^\s*error\s*:", build_log):
        return "REJECT", "Lean build log contains an error"
    if "Build completed successfully" not in build_log and "successfully built" not in build_log:
        return "INCONCLUSIVE", "Lean build log lacks a recognizable successful-build marker"

    audit = artifacts["lean_axiom_audit"].read_text(encoding="utf-8", errors="replace")
    if "EISAsyncVLPIVLSI.nodup_append_singleton" not in audit:
        return "REJECT", "axiom audit does not name the required theorem"
    if "sorryAx" in audit:
        return "REJECT", "theorem depends on sorryAx"
    axiom_match = re.search(r"depends on axioms:\s*\[(.*?)\]", audit, flags=re.DOTALL)
    if axiom_match:
        actual_axioms = {item.strip() for item in axiom_match.group(1).split(",") if item.strip()}
        unexpected = actual_axioms - ALLOWED_LEAN_KERNEL_AXIOMS
        if unexpected:
            return "REJECT", "theorem depends on unexpected axioms: " + ", ".join(sorted(unexpected))
    elif "does not depend on any axioms" not in audit:
        return "INCONCLUSIVE", "axiom audit output is not recognized"

    source = artifacts["lean_source"].read_text(encoding="utf-8")
    actual_header = _extract_theorem_header(source)
    expected_header = " ".join(EXPECTED_THEOREM_HEADER.split())
    if actual_header != expected_header:
        return "REJECT", "theorem statement differs from the versioned contract"
    if task.get("theorem_type_sha256") != theorem_type_sha256():
        return "REJECT", "theorem_type_sha256 does not match the versioned contract"

    if result.get("unresolved_obligations"):
        return "NEEDS_FOLLOWUP", "Lean helper is verified; declared obligations remain"
    return "ACCEPT", "Lean build, axiom audit, theorem contract, artifact hashes, and CI attestation passed"


KKA_REQUIRED_OPERATIONS = {
    "qkv_self", "qkv_mut", "qk_scale", "relative_position_bias",
    "shifted_window_mask", "softmax", "weighted_v",
    "mutual_cross_half_1", "mutual_cross_half_2", "concat", "out_proj",
    "normalization", "residual", "mlp_geglu", "window_partition",
}


def _verified_evidence_ids(result):
    output_hashes = {
        str(item.get("sha256", "")).lower()
        for item in result.get("outputs", [])
        if isinstance(item, dict) and item.get("sha256")
    }
    verified = set()
    for item in result.get("evidence", []):
        if not isinstance(item, dict):
            continue
        artifact = item.get("artifact", {})
        digest = str(artifact.get("sha256", "")).lower() if isinstance(artifact, dict) else ""
        if item.get("evidence_id") and digest and digest in output_hashes:
            verified.add(item["evidence_id"])
    return verified


def _evidence_is_bound_to_role(evidence_id, role, result):
    output = next((item for item in result.get("outputs", []) if item.get("role") == role), None)
    evidence = next((item for item in result.get("evidence", []) if item.get("evidence_id") == evidence_id), None)
    if not output or not evidence or not isinstance(evidence.get("artifact"), dict):
        return False
    return str(output.get("sha256", "")).lower() == str(evidence["artifact"].get("sha256", "")).lower()


def _kka_authorization(task):
    context = task["domain_context"]
    permissions = set(task["authorization"]["permissions"])
    if not {"READ", "COMPUTE_EXECUTE"}.issubset(permissions):
        return "KKA runtime result lacks READ and COMPUTE_EXECUTE task permissions"
    if "PAID_COST" in permissions or task["resource_budget"]["cost"]["limit"] != 0:
        return "KKA task exceeds the no-paid-compute policy"
    if not context["policy"]["forbid_electronic_softmax_in_kka_path"] or not context["policy"]["forbid_paid_compute"] or not context["policy"]["forbid_simulation"] or not context["policy"]["forbid_hardware_selection"]:
        return "KKA task policy does not preserve no-SoftMax/no-spend/no-simulation/no-hardware-selection constraints"
    approvals = set(task["authorization"]["approval_refs"])
    required_assets = {"vrt_source", "vrt_checkpoint", "spynet_checkpoint", "reds4_dataset"}
    declared_assets = [right["asset"] for right in context["rights_clearance"]]
    if set(declared_assets) != required_assets or len(declared_assets) != len(required_assets):
        return "KKA rights-clearance record must contain each required asset exactly once"
    uncleared = []
    for right in context["rights_clearance"]:
        if right["status"] not in ("CLEARED", "NOT_APPLICABLE"):
            uncleared.append(right["asset"])
        elif right["status"] == "CLEARED" and (not right["approval_ref"] or right["approval_ref"] not in approvals):
            uncleared.append(right["asset"] + ":approval_ref_missing")
    if uncleared:
        return "KKA runtime attempted before rights clearance: " + ", ".join(sorted(uncleared))
    return None


def _validate_kka_g1_trace(task, result, artifacts):
    trace_path = artifacts.get("g1_tmsa_trace")
    if trace_path is None:
        return "INCONCLUSIVE", "G1 TMSA runtime trace artifact is missing"
    verified_ids = _verified_evidence_ids(result)
    if not any(
        item.get("evidence_type") == "g1_tmsa_trace"
        and item.get("classification") == "MEASURED"
        and _evidence_is_bound_to_role(item.get("evidence_id"), "g1_tmsa_trace", result)
        for item in result.get("evidence", [])
    ):
        return "INCONCLUSIVE", "G1 TMSA trace lacks hash-linked MEASURED evidence"
    trace = _json_artifact(trace_path)
    if not isinstance(trace, dict):
        return "REJECT", "G1 TMSA trace is not valid JSON object data"
    context = task["domain_context"]
    target = context["diagnostic_target"]["module_path"]
    if trace.get("trace_schema_version") != "EIS-VRT-G1-TRACE-1.1":
        return "REJECT", "G1 trace schema version does not match the pinned instrumentation contract"
    if trace.get("upstream_commit") != context["reference"]["commit"]:
        return "REJECT", "G1 trace upstream commit does not match the pinned VRT commit"
    if trace.get("task") != context["reference"]["task"]:
        return "REJECT", "G1 trace task identifier does not match the pinned workload"
    if trace.get("status") != "RUNTIME_ACTIVATION_TRACE_CAPTURED":
        return "INCONCLUSIVE", "G1 trace does not report completed runtime activation capture"
    config = trace.get("model_config")
    if not isinstance(config, dict):
        return "INCONCLUSIVE", "G1 trace lacks model_config"
    if config.get("img_size") != [6, 64, 64]:
        return "REJECT", "G1 trace model img_size differs from the declared diagnostic slice"
    config_digest = hashlib.sha256(json.dumps(config, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    if trace.get("model_config_sha256") != config_digest:
        return "REJECT", "G1 trace model_config_sha256 does not match canonical model_config JSON"
    if not isinstance(config.get("embed_dims"), list) or not config["embed_dims"] or config["embed_dims"][0] != 120:
        return "REJECT", "G1 trace does not show the declared 120-channel stage-1 embedding"
    if not isinstance(config.get("num_heads"), list) or not config["num_heads"] or config["num_heads"][0] != 6:
        return "REJECT", "G1 trace does not show the declared six-head stage-1 configuration"

    checkpoint = trace.get("checkpoint")
    input_data = trace.get("input")
    if not isinstance(checkpoint, dict) or not re.fullmatch(r"[0-9a-fA-F]{64}", str(checkpoint.get("sha256", ""))):
        return "INCONCLUSIVE", "G1 trace lacks a valid checkpoint digest"
    if not isinstance(input_data, dict) or not isinstance(input_data.get("frame_sha256"), list) or len(input_data["frame_sha256"]) != 6:
        return "INCONCLUSIVE", "G1 trace lacks six input-frame SHA-256 digests"
    if input_data.get("shape") != [6, 3, 64, 64] or not re.fullmatch(r"[0-9a-fA-F]{64}", str(input_data.get("tensor_sha256", ""))):
        return "REJECT", "G1 trace input crop shape or tensor digest is invalid"

    input_roles = {}
    for item in task.get("inputs", []):
        role = item.get("role")
        digest = item.get("sha256")
        if role and digest:
            input_roles.setdefault(role, set()).add(digest.lower())
    checkpoint_hashes = input_roles.get("vrt_checkpoint", set())
    spynet_hashes = input_roles.get("spynet_checkpoint", set())
    frame_hashes = input_roles.get("reds4_input_frame", set())
    if not checkpoint_hashes or not spynet_hashes or len(frame_hashes) < 6:
        return "INCONCLUSIVE", "Task must pin VRT, SpyNet, and six REDS4 input-frame digests"
    if checkpoint["sha256"].lower() not in checkpoint_hashes:
        return "REJECT", "G1 trace checkpoint digest does not match the Task input"
    if not {str(value).lower() for value in input_data["frame_sha256"]}.issubset(frame_hashes):
        return "REJECT", "G1 trace frame digests do not match the Task input manifest"
    required_input_hashes = {item["sha256"].lower() for item in task.get("inputs", []) if item.get("sha256")}
    result_input_hashes = {str(value).lower() for value in result["provenance"]["input_hashes"]}
    if required_input_hashes and not required_input_hashes.issubset(result_input_hashes):
        return "REJECT", "Result provenance omits one or more Task input digests"

    records = trace.get("attention_trace_records")
    if not isinstance(records, list):
        return "INCONCLUSIVE", "G1 trace lacks attention_trace_records"
    target_records = [item for item in records if isinstance(item, dict) and item.get("module") == target]
    required_calls = {"self", "mutual_cross_half_1", "mutual_cross_half_2"}
    call_kinds = {item.get("call_kind") for item in target_records}
    if not required_calls.issubset(call_kinds):
        return "INCONCLUSIVE", "target TMSA trace is missing self or mutual cross-half calls"
    if "unexpected_additional_call" in call_kinds:
        return "REJECT", "target TMSA trace contains an unexpected attention call"

    summary_fields = (
        "q", "k", "v", "raw_qk_before_bias_mask",
        "attention_logits_after_bias_and_mask", "softmax_probabilities", "attention_times_v",
    )
    for item in target_records:
        for field in summary_fields:
            summary = item.get(field)
            if not isinstance(summary, dict) or summary.get("finite") is not True:
                return "REJECT", f"G1 trace has missing or non-finite {field} summary"
        delta = item.get("diagnostic_vs_upstream_max_abs_diff")
        if not isinstance(delta, (int, float)) or not math.isfinite(delta) or delta < 0:
            return "REJECT", "G1 trace has invalid diagnostic-vs-upstream difference"
        n = item.get("token_count")
        if not isinstance(n, int) or n <= 0:
            return "REJECT", "G1 trace has invalid token_count"
        if item.get("call_kind") == "mutual_cross_half_1":
            if item.get("query_token_range") != [n, 2 * n] or item.get("key_value_token_range") != [0, n]:
                return "REJECT", "mutual cross-half 1 token ranges violate the pinned TMSA contract"
        if item.get("call_kind") == "mutual_cross_half_2":
            if item.get("query_token_range") != [0, n] or item.get("key_value_token_range") != [n, 2 * n]:
                return "REJECT", "mutual cross-half 2 token ranges violate the pinned TMSA contract"

    io_records = trace.get("module_io_trace_records")
    if not isinstance(io_records, list):
        return "INCONCLUSIVE", "G1 trace lacks module_io_trace_records"
    io_by_module = {item.get("module"): item for item in io_records if isinstance(item, dict)}
    for suffix in ("qkv_self", "qkv_mut", "proj"):
        module_name = f"{target}.{suffix}"
        item = io_by_module.get(module_name)
        if item is None:
            return "INCONCLUSIVE", f"G1 trace lacks {suffix} input/output capture"
        for direction in ("input", "output"):
            summary = item.get(direction)
            if not isinstance(summary, dict) or summary.get("finite") is not True:
                return "REJECT", f"G1 trace {suffix} {direction} summary is missing or non-finite"
    return "ACCEPT", "Pinned VRT G1 TMSA trace, target calls, tensor summaries, and projection hooks validated"


def _kka_workload(task, result, artifacts, artifact_root):
    task_context = task.get("domain_context")
    result_context = result.get("domain_context")
    if not isinstance(task_context, dict) or not isinstance(result_context, dict):
        return "REJECT", "KKA task/result domain_context is missing"
    echo_fields = (
        "profile", "operator_contract_id", "operator_contract_version",
        "workload_id", "reference_commit", "diagnostic_target", "requested_gate",
    )
    expected = {
        "profile": task_context["profile"],
        "operator_contract_id": task_context["operator_contract_id"],
        "operator_contract_version": task_context["operator_contract_version"],
        "workload_id": task_context["workload_id"],
        "reference_commit": task_context["reference"]["commit"],
        "diagnostic_target": task_context["diagnostic_target"],
        "requested_gate": task_context["requested_gate"],
    }
    for field in echo_fields:
        if result_context.get(field) != expected[field]:
            return "REJECT", f"KKA Result domain_context {field} does not match the Task"

    auth_error = _kka_authorization(task)
    if auth_error:
        return "REJECT", auth_error

    # Custody is a mandatory acceptance boundary for every KKA Task.
    # The adapter classifies an absent declaration as INCONCLUSIVE; never
    # use schema validation or legacy fixtures as a reason to skip it.
    custody_decision, custody_reason = evaluate_task_input_custody(task, result, artifact_root)
    if custody_decision != "ACCEPT":
        return custody_decision, custody_reason
    receipt_decision, receipt_reason = validate_custody_receipts(task, result)
    if receipt_decision != "ACCEPT":
        return receipt_decision, receipt_reason

    if task_context["requested_gate"] == "WORKLOAD":
        return "INCONCLUSIVE", "KKA full-workload acceptance requires the later quality and complete-system energy profile"

    softmax = result_context["softmax_policy"]
    if task_context["requested_gate"] == "G2_OPERATOR" and softmax["observed_in_kka_path"] is True:
        return "REJECT", "conventional electronic SoftMax is present inside the claimed KKA path"

    trace_decision, trace_reason = _validate_kka_g1_trace(task, result, artifacts)
    if trace_decision != "ACCEPT":
        return trace_decision, trace_reason
    if task_context["requested_gate"] == "G1_TRACE":
        return "ACCEPT", trace_reason

    schedule_context = result_context["schedule_validation"]
    if schedule_context["status"] == "FAIL":
        return "REJECT", "operand schedule or buffer-credit validation failed"
    if schedule_context["status"] != "PASS":
        return "INCONCLUSIVE", "operand schedule and buffer-credit validation has not passed"
    schedule_path = artifacts.get("schedule_validation")
    if not schedule_path or not _evidence_is_bound_to_role(schedule_context["evidence_id"], "schedule_validation", result):
        return "INCONCLUSIVE", "hash-linked operand schedule validation evidence is missing"
    schedule_evidence = next((item for item in result.get("evidence", []) if item.get("evidence_id") == schedule_context["evidence_id"]), None)
    if not schedule_evidence or schedule_evidence.get("classification") not in ("DERIVED", "FORMALLY_PROVED", "MEASURED"):
        return "INCONCLUSIVE", "operand schedule validation evidence classification is insufficient"
    schedule = _json_artifact(schedule_path)
    if not isinstance(schedule, dict):
        return "REJECT", "operand schedule validation artifact is not a JSON object"
    task_input_roles = {
        item.get("role"): item.get("sha256", "").lower()
        for item in task.get("inputs", [])
        if item.get("role") in ("g2_operand_schedule", "buffer_credit_config") and item.get("sha256")
    }
    if not {"g2_operand_schedule", "buffer_credit_config"}.issubset(task_input_roles):
        return "INCONCLUSIVE", "G2 Task lacks hash-pinned operand schedule and buffer-credit inputs"
    if (
        schedule.get("status") != "PASS"
        or schedule.get("operand_schedule_sha256", "").lower() != task_input_roles["g2_operand_schedule"]
        or schedule.get("buffer_credit_config_sha256", "").lower() != task_input_roles["buffer_credit_config"]
    ):
        return "REJECT", "schedule validation artifact does not match the pinned Task schedule/config inputs"
    if (
        schedule.get("identity_fields") != ["opId", "stepId", "cfgId"]
        or schedule.get("config_epoch_field") != "cfgId"
        or not all(schedule.get(flag) is True for flag in ("token_conservation", "op_id_unique", "step_id_contiguous", "cfg_epoch_consistent"))
    ):
        return "REJECT", "operand schedule violates identity, uniqueness, conservation, ordering, or epoch invariants"
    capacities = schedule.get("buffer_capacities")
    watermarks = schedule.get("watermarks")
    if (
        not isinstance(capacities, dict)
        or any(not isinstance(capacities.get(name), int) or capacities[name] <= 0 for name in ("capA", "capB", "capOut"))
        or not isinstance(watermarks, dict)
        or not isinstance(watermarks.get("low"), int)
        or not isinstance(watermarks.get("high"), int)
        or watermarks["low"] < 0 or watermarks["high"] <= watermarks["low"]
    ):
        return "INCONCLUSIVE", "operand schedule lacks valid buffer capacities or watermark thresholds"

    if softmax["observed_in_kka_path"] is True:
        return "REJECT", "conventional electronic SoftMax is present inside the claimed KKA path"
    if softmax["observed_in_kka_path"] is not False:
        return "INCONCLUSIVE", "KKA SoftMax boundary has not been independently resolved"

    evidence_ids = _verified_evidence_ids(result)
    evidence_by_id = {item.get("evidence_id"): item for item in result.get("evidence", []) if isinstance(item, dict)}
    audit_id = softmax["audit_evidence_id"]
    audit_evidence = evidence_by_id.get(audit_id)
    audit_path = artifacts.get("softmax_boundary_audit")
    if not audit_id or audit_id not in evidence_ids or audit_path is None or not _evidence_is_bound_to_role(audit_id, "softmax_boundary_audit", result):
        return "INCONCLUSIVE", "verified SoftMax boundary audit evidence/artifact is missing"
    if audit_evidence.get("classification") not in ("DERIVED", "FORMALLY_PROVED", "MEASURED"):
        return "INCONCLUSIVE", "SoftMax boundary audit has insufficient evidence classification"
    audit = _json_artifact(audit_path)
    if not isinstance(audit, dict):
        return "REJECT", "SoftMax boundary audit artifact is not a JSON object"
    if audit.get("observed_in_kka_path") is True or audit.get("electronic_softmax_nodes_in_kka_path"):
        return "REJECT", "SoftMax boundary audit found electronic SoftMax inside the claimed KKA path"
    if audit.get("observed_in_kka_path") is not False or audit.get("reference_commit") != task_context["reference"]["commit"] or not audit.get("operator_boundary"):
        return "INCONCLUSIVE", "SoftMax boundary audit lacks pinned-reference or operator-boundary detail"
    if softmax["observed_in_kka_path"] is not audit["observed_in_kka_path"]:
        return "REJECT", "Result SoftMax declaration contradicts the hash-verified audit artifact"

    dispositions_path = artifacts.get("operator_dispositions")
    spec_path = artifacts.get("kka_operator_spec")
    comparison_path = artifacts.get("operator_comparison")
    if not dispositions_path or not spec_path or not comparison_path:
        return "INCONCLUSIVE", "hash-verified operator dispositions, KKA specification, and comparison artifacts are required"
    disposition_artifact = _json_artifact(dispositions_path)
    spec_artifact = _json_artifact(spec_path)
    comparison_artifact = _json_artifact(comparison_path)
    if not isinstance(disposition_artifact, list) or not isinstance(spec_artifact, dict) or not isinstance(comparison_artifact, dict):
        return "REJECT", "KKA operator evidence artifacts have invalid JSON structure"

    dispositions = result_context["operator_dispositions"]
    if disposition_artifact != dispositions:
        return "REJECT", "Result operator dispositions differ from the hash-verified disposition artifact"
    disposition_by_id = {item["operation_id"]: item for item in dispositions}
    if len(disposition_by_id) != len(dispositions):
        return "REJECT", "operator disposition inventory contains duplicate operation IDs"
    missing_ops = KKA_REQUIRED_OPERATIONS - disposition_by_id.keys()
    if missing_ops:
        return "INCONCLUSIVE", "operator inventory is incomplete: " + ", ".join(sorted(missing_ops))
    unresolved = sorted(
        operation_id for operation_id, item in disposition_by_id.items()
        if item["disposition"] == "UNRESOLVED"
    )
    if unresolved:
        return "INCONCLUSIVE", "operator dispositions remain unresolved: " + ", ".join(unresolved)
    for operation_id, item in disposition_by_id.items():
        evidence_id = item.get("evidence_id")
        if not evidence_id or evidence_id not in evidence_ids or not item.get("rationale") or not item.get("owner"):
            return "INCONCLUSIVE", f"operator disposition lacks rationale, owner, or hash-linked evidence: {operation_id}"
        if item["epistemic_tag"] == "MEASURED" and evidence_by_id[evidence_id].get("classification") != "MEASURED":
            return "REJECT", f"MEASURED operator disposition has non-MEASURED evidence: {operation_id}"

    observable = result_context["kka_observable"]
    spec_observable = spec_artifact.get("observable")
    if spec_artifact.get("operator_contract_id") != task_context["operator_contract_id"] or spec_artifact.get("operator_contract_version") != task_context["operator_contract_version"]:
        return "REJECT", "KKA operator specification identifies a different contract version"
    if not isinstance(spec_observable, dict) or spec_observable.get("definition") != observable["definition"] or spec_observable.get("epistemic_tag") != observable["epistemic_tag"]:
        return "REJECT", "Result KKA observable differs from the hash-verified operator specification"
    comparison = result_context["comparison"]
    if not _evidence_is_bound_to_role(observable.get("evidence_id"), "kka_operator_spec", result):
        return "INCONCLUSIVE", "KKA observable evidence is not bound to the hash-verified operator specification"
    if not _evidence_is_bound_to_role(comparison.get("evidence_id"), "operator_comparison", result):
        return "INCONCLUSIVE", "KKA comparison evidence is not bound to the hash-verified comparison artifact"
    comparison_fields = ("status", "same_input", "reference_commit", "operator_boundary", "tolerance_spec", "protocol_version")
    if any(comparison_artifact.get(field) != comparison.get(field) for field in comparison_fields):
        return "REJECT", "Result comparison fields differ from the hash-verified comparison artifact"

    observable = result_context["kka_observable"]
    if not observable["definition"] or observable["epistemic_tag"] in ("ASSUMED", "UNKNOWN"):
        return "INCONCLUSIVE", "KKA observable is not yet defined beyond assumption/unknown"
    observable_id = observable["evidence_id"]
    if not observable_id or observable_id not in evidence_ids:
        return "INCONCLUSIVE", "KKA observable evidence is not hash-linked"
    if evidence_by_id[observable_id].get("classification") not in ("DERIVED", "FORMALLY_PROVED", "MEASURED"):
        return "INCONCLUSIVE", "KKA observable evidence classification is insufficient"

    comparison = result_context["comparison"]
    if comparison["status"] == "FAIL":
        return "REJECT", "same-input KKA operator comparison failed its declared tolerance"
    if comparison["status"] != "PASS":
        return "INCONCLUSIVE", "same-input KKA operator comparison has not passed"
    comparison_id = comparison["evidence_id"]
    if (
        not comparison["tolerance_spec"] or not comparison["protocol_version"]
        or comparison["same_input"] is not True
        or comparison["reference_commit"] != task_context["reference"]["commit"]
        or not comparison["operator_boundary"]
        or comparison["operator_boundary"] != audit["operator_boundary"]
        or not comparison_id or comparison_id not in evidence_ids
        or evidence_by_id[comparison_id].get("classification") not in ("MEASURED", "DERIVED")
    ):
        return "INCONCLUSIVE", "KKA comparison lacks same-input, pinned-reference, tolerance, boundary, or evidence provenance"
    return "ACCEPT", "KKA operator boundary, audited SoftMax exclusion, complete dispositions, observable, and same-input comparison passed"


def _workload(task, result, artifacts):
    required = {"operator_graph", "softmax_sites", "kka_substitution_map", "baseline_metrics"}
    missing = required - artifacts.keys()
    claims_no_softmax = bool(
        isinstance(result.get("provenance"), dict)
        and isinstance(result["provenance"].get("environment"), dict)
        and result["provenance"]["environment"].get("claims_no_softmax_lowering")
    )
    if claims_no_softmax and ({"softmax_sites", "kka_substitution_map"} & missing):
        return "REJECT", "no-SoftMax claim lacks explicit SoftMax-site inventory or KKA substitution map"
    if missing:
        return "INCONCLUSIVE", "runtime workload evidence is incomplete: " + ", ".join(sorted(missing))

    graph = _json_artifact(artifacts["operator_graph"])
    sites = _json_artifact(artifacts["softmax_sites"])
    mapping = _json_artifact(artifacts["kka_substitution_map"])
    metrics = _json_artifact(artifacts["baseline_metrics"])
    if not isinstance(graph, dict) or not graph:
        return "REJECT", "operator_graph artifact is not a non-empty JSON object"
    if not isinstance(sites, list):
        return "REJECT", "softmax_sites artifact must be a JSON array"
    if not isinstance(mapping, dict):
        return "REJECT", "kka_substitution_map artifact must be a JSON object"
    if not isinstance(metrics, dict):
        return "INCONCLUSIVE", "baseline metric artifact is missing or unreadable"

    for key in ("checkpoint_sha256", "dataset_manifest_sha256"):
        if not re.fullmatch(r"[0-9a-fA-F]{64}", str(metrics.get(key, ""))):
            return "INCONCLUSIVE", f"runtime provenance is missing a valid {key}"
    metric_defs = metrics.get("metrics")
    if not isinstance(metric_defs, dict):
        return "INCONCLUSIVE", "measured PSNR/SSIM/LPIPS baseline is missing"
    for key in ("psnr", "ssim", "lpips"):
        item = metric_defs.get(key)
        if not isinstance(item, dict) or not isinstance(item.get("value"), (int, float)):
            return "INCONCLUSIVE", f"measured {key.upper()} value is missing"
        if not item.get("unit") or not item.get("definition"):
            return "REJECT", f"{key.upper()} metric lacks unit or definition"
    if not any(
        isinstance(e, dict) and e.get("classification") == "MEASURED"
        and e.get("evidence_type") == "metric_log"
        for e in result.get("evidence", [])
    ):
        return "INCONCLUSIVE", "workload metrics are not supported by MEASURED evidence"
    if result.get("unresolved_obligations"):
        return "NEEDS_FOLLOWUP", "workload artifacts exist but obligations remain"
    return "ACCEPT", "workload graph, operator sites, KKA map, and measured baseline passed"


def evaluate(task: dict[str, Any], result: dict[str, Any], artifact_root: str | Path,
             ci_attestation: dict[str, Any] | None = None) -> dict[str, str]:
    """Return a deterministic decision and reason; never trusts worker acceptance."""
    err = _required_envelope_error(task, result)
    if err:
        return {"decision": "REJECT", "reason": err}
    if result.get("status") != "SUCCEEDED":
        return {"decision": "INCONCLUSIVE", "reason": "worker did not report successful execution"}
    if result.get("task_id") != task.get("task_id"):
        return {"decision": "REJECT", "reason": "task_id mismatch"}

    artifacts, artifact_error = _load_artifacts(result, Path(artifact_root))
    if artifact_error:
        return {"decision": "REJECT", "reason": artifact_error}

    agent_type = task.get("agent_type")
    if agent_type == "formal_methods":
        decision, reason = _formal_methods(task, result, artifacts, ci_attestation)
    elif agent_type == "workload_software":
        if (task.get("contract_id"), task.get("contract_version")) == KKA_TASK_CONTRACT:
            context = task.get("domain_context")
            if not isinstance(context, dict) or context.get("profile") != "EIS-KKA-VRT-TMSA-001":
                decision, reason = "REJECT", "KKA contract requires its versioned KKA domain_context profile"
            else:
                decision, reason = _kka_workload(task, result, artifacts, artifact_root)
        else:
            decision, reason = _workload(task, result, artifacts)
    else:
        decision, reason = "INCONCLUSIVE", "no deterministic evaluator is registered for this agent_type"
    return {"decision": decision, "reason": reason}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True, type=Path)
    parser.add_argument("--result", required=True, type=Path)
    parser.add_argument("--artifact-root", required=True, type=Path)
    parser.add_argument("--ci-attestation", type=Path)
    args = parser.parse_args()
    task = json.loads(args.task.read_text(encoding="utf-8"))
    result = json.loads(args.result.read_text(encoding="utf-8"))
    ci = json.loads(args.ci_attestation.read_text(encoding="utf-8")) if args.ci_attestation else None
    outcome = evaluate(task, result, args.artifact_root, ci)
    print(json.dumps(outcome, indent=2, sort_keys=True))
    return 0 if outcome["decision"] == "ACCEPT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
