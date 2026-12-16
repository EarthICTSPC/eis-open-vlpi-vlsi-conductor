#!/usr/bin/env python3
"""Build an in-job Formal Methods result and pass it through the deterministic gate."""
from __future__ import annotations
import hashlib
import json
import os
import subprocess
from pathlib import Path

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
def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

task = {
    "task_id": "FM-2026-001",
    "contract_id": "EIS-LEAN-TOKEN-UNIQUENESS",
    "contract_version": "0.1.0",
    "agent_type": "formal_methods",
    "assigned_worker": "formal_methods",
    "declared_commit": commit,
    "theorem_type_sha256": theorem_type_sha256(),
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
        "sha256": digest(path),
    })
result = {
    "task_id": task["task_id"],
    "attempt_id": f"CI-{run_id}",
    "worker_id": "formal_methods",
    "worker_version": "Lean 4.36.0 / EIS CI harness",
    "status": "SUCCEEDED",
    "outputs": outputs,
    "evidence": [
        {"evidence_id": "LEAN-BUILD", "classification": "FORMALLY_PROVED"},
        {"evidence_id": "LEAN-AXIOMS", "classification": "FORMALLY_PROVED"},
        {"evidence_id": "GITHUB-CI", "classification": "DERIVED"},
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
    "assumptions": [
        "Resource consumption is not instrumented by this acceptance harness."
    ],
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
(OUT / "task.json").write_text(json.dumps(task, indent=2), encoding="utf-8")
(OUT / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
(OUT / "ci_attestation.json").write_text(json.dumps(ci, indent=2), encoding="utf-8")
decision = evaluate(task, result, ROOT, ci)
(OUT / "decision.json").write_text(json.dumps(decision, indent=2), encoding="utf-8")
print(json.dumps(decision, indent=2, sort_keys=True))
if decision["decision"] not in {"ACCEPT", "NEEDS_FOLLOWUP"}:
    raise SystemExit(1)
