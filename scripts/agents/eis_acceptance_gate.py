"""Deterministic EIS agent-result acceptance gate.

This module is intentionally vendor/model agnostic and uses only Python's
standard library. It evaluates evidence; it never trusts worker self-acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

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
    "workload_software": ("EIS-VRT-REDS4-KKA-OPERATOR", "0.1.0"),
}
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
    if (task.get("contract_id"), task.get("contract_version")) != expected_contract:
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
        other = result.get("resource_usage", {}).get("other", {})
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
    usage = result.get("resource_usage")
    if not isinstance(usage, dict) or not {"elapsed_time", "compute", "memory", "cost"}.issubset(usage):
        return "resource_usage is incomplete"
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
