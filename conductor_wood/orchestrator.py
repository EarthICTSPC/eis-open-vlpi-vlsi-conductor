"""Task intake, immutable snapshots and deterministic local MachineVerdict records."""
from __future__ import annotations
import json
from typing import Any, Callable
from ledger import WoodLedger, canonical_json, sha256_text
from runtime import evaluate_all, public_only_check

EVALUATOR_VERSION = "wood-local-evaluator/0.2.0"

def intake_and_evaluate(task_id: str, graph: dict[str, Any], ledger: WoodLedger,
                        worker: Callable[[dict[str, Any]], Any] | None = None) -> dict[str, Any]:
    if not isinstance(task_id, str) or not task_id.strip():
        raise ValueError("TASK_ID_REQUIRED")
    allowed, reason = public_only_check(graph)
    if not allowed:
        raise ValueError(reason or "PUBLIC_ONLY_POLICY_VIOLATION")

    # Canonical serialize/parse creates a detached snapshot; subsequent caller
    # mutation cannot alter the bytes evaluated or the ledger's recorded input.
    snapshot_json = canonical_json(graph)
    snapshot = json.loads(snapshot_json)
    snapshot_sha256 = sha256_text(snapshot_json)
    snapshot_event = ledger.record_task_snapshot(task_id, {
        "task_id": task_id, "scope": "PUBLIC_ONLY", "snapshot_json": snapshot_json,
        "snapshot_sha256": snapshot_sha256, "evaluator_version": EVALUATOR_VERSION
    })

    worker_result = None
    if worker is not None:
        try:
            worker_result = worker(json.loads(snapshot_json))
            if not isinstance(worker_result, dict):
                worker_result = {"worker_return_type": type(worker_result).__name__}
            ledger.record_worker_result(task_id, worker_result)
        except Exception as exc:
            worker_result = {"worker_exception_type": type(exc).__name__}
            ledger.record_worker_result(task_id, worker_result)

    verdicts = []
    for evaluated in evaluate_all(snapshot):
        material = {
            "task_id": task_id,
            "snapshot_sha256": snapshot_sha256,
            "evaluator_version": EVALUATOR_VERSION,
            "lowering_id": evaluated["lowering_id"],
            "verdict": evaluated["verdict"],
            "primary_reason_code": evaluated.get("primary_reason_code"),
            "reason_codes": evaluated.get("reason_codes", []),
            "foundation_digest": evaluated.get("foundation_digest"),
            "lift_digest": evaluated.get("lift_digest"),
            "embodiment_id": evaluated.get("embodiment_id")
        }
        record = {"record_type": "WOOD_MACHINE_VERDICT", **material}
        record["verdict_id"] = sha256_text(canonical_json(material))
        ledger.record_machine_verdict(record)
        verdicts.append(record)

    return {
        "task_id": task_id, "snapshot_sha256": snapshot_sha256,
        "snapshot_event_sha256": snapshot_event, "worker_result_recorded": worker is not None,
        "verdicts": verdicts, "ledger_integrity": ledger.verify_chain()
    }
