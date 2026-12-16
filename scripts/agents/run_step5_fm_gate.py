#!/usr/bin/env python3
"""Build a schema-valid Formal Methods result and pass it through the deterministic gate."""
from __future__ import annotations
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from eis_acceptance_gate import evaluate, theorem_type_sha256

ROOT = Path.cwd().resolve()
OUT = ROOT / "artifacts" / "step5"
OUT.mkdir(parents=True, exist_ok=True)
BUILD = OUT / "lean_build.log"
AUDIT = OUT / "lean_axiom_audit.log"
SOURCE = ROOT / "research" / "dataflow" / "lean" / "EISAsyncVLPIVLSI" / "Protocol.lean"
for path in (BUILD, AUDIT, SOURCE):
    if not path.is_file():
        raise SystemExit(f"required evidence file missing: {path}")

commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
run_id = os.environ.get("GITHUB_RUN_ID", "local")
workflow = os.environ.get("GITHUB_WORKFLOW", "local-step5-acceptance")
stamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

task_context = {
    "task_id": "FM-2026-001",
    "contract_id": "EIS-LEAN-TOKEN-UNIQUENESS",
    "contract_version": "0.1.0",
    "agent_type": "formal_methods",
    "assigned_worker": "formal_methods",
    "declared_commit": commit,
    "theorem_type_sha256": theorem_type_sha256(),
}
task_envelope = {
    "task_id": "FM-2026-001",
    "task_type": "prove",
    "contract_id": "EIS-LEAN-TOKEN-UNIQUENESS",
    "contract_version": "0.1.0",
    "objective": "Repair and verify nodup_append_singleton under Lean 4.36.0 without changing its theorem statement.",
    "inputs": [{
        "uri": "research/dataflow/lean/EISAsyncVLPIVLSI/Protocol.lean",
        "media_type": "text/plain",
        "sha256": digest(SOURCE),
        "role": "Lean protocol source",
    }],
    "required_capabilities": ["lean4:4.36.0", "lake-build", "axiom-audit"],
    "acceptance_criteria": [
        {"criterion_id": "FM-CI", "description": "Pinned Lean 4.36.0 lake build is green for the declared commit", "verification": "DETERMINISTIC", "evaluator": "EIS-AGENT-ACCEPTANCE-GATE-001"},
        {"criterion_id": "FM-AXIOMS", "description": "The theorem has no sorryAx or non-baseline axioms", "verification": "DETERMINISTIC", "evaluator": "EIS-AGENT-ACCEPTANCE-GATE-001"},
        {"criterion_id": "FM-TYPE", "description": "The theorem statement and versioned theorem type digest are unchanged", "verification": "DETERMINISTIC", "evaluator": "EIS-AGENT-ACCEPTANCE-GATE-001"},
    ],
    "dependencies": [],
    "assigned_worker": "formal_methods",
    "authorization": {"permissions": ["READ", "COMPUTE_EXECUTE"], "approval_refs": []},
    "resource_budget": {
        "wall_time": {"limit": 900, "unit": "seconds"},
        "compute": {"limit": 2000, "unit": "joules_estimate"},
        "memory": {"limit": 4096, "unit": "MiB"},
        "cost": {"limit": 0, "unit": "USD"},
        "max_concurrency": 1,
    },
    "deadline": None,
    "retry_policy": {
        "max_attempts": 1,
        "retryable_failure_classes": [],
        "backoff": "none",
        "idempotency": "NO_SIDE_EFFECTS",
    },
    "priority": 1,
    "created_by": "EIS CI workflow",
    "created_at": stamp,
}
outputs = []
for role, path in (
    ("lean_build_log", BUILD),
    ("lean_axiom_audit", AUDIT),
    ("lean_source", SOURCE),
):
    outputs.append({
        "role": role,
        "uri": str(path.relative_to(ROOT)),
        "media_type": "text/plain",
        "sha256": digest(path),
    })

def evidence(evidence_id, evidence_type, claim, classification, artifact):
    return {
        "evidence_id": evidence_id,
        "evidence_type": evidence_type,
        "claim": claim,
        "classification": classification,
        "source": "EIS Step 5 GitHub Actions run",
        "artifact": artifact,
        "tool": "Lean 4.36.0 / Lake",
        "tool_version": "leanprover/lean4:v4.36.0",
        "input_hashes": [digest(SOURCE)],
        "timestamp": stamp,
        "clock_basis": "GitHub Actions UTC",
        "limitations": ["Formal helper proof only; global token uniqueness remains open."],
    }

result = {
    "task_id": task_context["task_id"],
    "attempt_id": f"CI-{run_id}",
    "worker_id": "formal_methods",
    "worker_version": "Lean 4.36.0 / EIS CI harness",
    "status": "SUCCEEDED",
    "started_at": stamp,
    "finished_at": stamp,
    "outputs": outputs,
    "evidence": [
        evidence("LEAN-BUILD", "lean_build", "Standalone protocol project compiles", "FORMALLY_PROVED",
                 {"uri": str(BUILD.relative_to(ROOT)), "media_type": "text/plain", "sha256": digest(BUILD)}),
        evidence("LEAN-AXIOMS", "axiom_check", "Token uniqueness helper has no non-baseline axioms", "FORMALLY_PROVED",
                 {"uri": str(AUDIT.relative_to(ROOT)), "media_type": "text/plain", "sha256": digest(AUDIT)}),
        evidence("GITHUB-CI", "ci_run", "Pinned Lean build and gate workflow passed", "DERIVED",
                 {"uri": f"https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/{run_id}", "media_type": "text/uri-list"}),
    ],
    "provenance": {
        "input_hashes": [digest(SOURCE)],
        "source_revisions": [commit],
        "environment": {
            "lean_toolchain": "leanprover/lean4:v4.36.0",
            "ci_provider": "github_actions",
            "workflow": workflow,
            "run_id": run_id,
        },
    },
    "assumptions": ["Resource consumption is not instrumented by this acceptance harness."],
    "uncertainties": [],
    "resource_usage": {
        "elapsed_time": {"value": 0, "unit": "not_instrumented"},
        "compute": {"value": 0, "unit": "not_instrumented"},
        "memory": {"value": 0, "unit": "not_instrumented"},
        "cost": {"value": 0, "unit": "not_instrumented"},
    },
    "unresolved_obligations": [
        "Global token-ID uniqueness and multiset conservation remain separate proof obligations."
    ],
}
ci = {
    "run_id": run_id,
    "commit_sha": commit,
    "conclusion": "success",
    "workflow": workflow,
}

# Validate the actual task and result against the existing EIS schemas before evaluation.
for schema_path, instance in (
    (ROOT / "architecture/agents/schema/EIS-AGENT-TASK-001.schema.json", task_envelope),
    (ROOT / "architecture/agents/schema/EIS-AGENT-RESULT-001.schema.json", result),
):
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance))
    if errors:
        raise SystemExit("schema validation failed: " + "; ".join(error.message for error in errors))

(OUT / "task.json").write_text(json.dumps(task_envelope, indent=2), encoding="utf-8")
(OUT / "acceptance_context.json").write_text(json.dumps(task_context, indent=2), encoding="utf-8")
(OUT / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
(OUT / "ci_attestation.json").write_text(json.dumps(ci, indent=2), encoding="utf-8")
decision = evaluate(task_context, result, ROOT, ci)
(OUT / "decision.json").write_text(json.dumps(decision, indent=2), encoding="utf-8")
print(json.dumps(decision, indent=2, sort_keys=True))
if decision["decision"] not in {"ACCEPT", "NEEDS_FOLLOWUP"}:
    raise SystemExit(1)
