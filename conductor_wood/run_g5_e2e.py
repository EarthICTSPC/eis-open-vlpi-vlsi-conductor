"""G5 live MCP Tasks -> G4 Conductor adapter synthetic integration."""
from __future__ import annotations
import base64, copy, hashlib, json, os, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "conductor_wood"))
from ledger import WoodLedger
from orchestrator import intake_and_evaluate, replay_task
from specialist_binding import bind_specialist_result

TASK_ID = "EIS-MCP-TO-CONDUCTOR-E2E-001"
NOW = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
WORKER = {"worker_id": "mcp-inspector-modern-tasks-fixture", "worker_version": "2.20.0"}
INPUT = {"uri": "input:synthetic.bin", "media_type": "application/octet-stream", "sha256": "a" * 64}

def task_contract(task_id=TASK_ID):
    return {"task_id": task_id, "inputs": [dict(INPUT)]}

def prepare_ledger(db_path, task):
    graph = json.loads((ROOT / "conductor_wood/fixtures/shared-foundation-two-lowerings.json").read_text())
    graph["specialist_task"] = task
    ledger = WoodLedger(str(db_path))
    intake_and_evaluate(task["task_id"], graph, ledger)
    return ledger

def records_from_receipt(task, receipt, artifact):
    remote_id = receipt["service_task_id"]
    attempt_id = "g5-attempt-001"
    input_bindings = [{"artifact_id": INPUT["uri"], "sha256": INPUT["sha256"]}]
    polls = receipt["polls"]
    events = [{
        "sequence": i + 1,
        "event_id": f"mcp-task-poll-{i + 1}",
        "event_type": "task.status",
        "occurred_at": NOW,
        "source": "service",
        "detail": poll["status"],
    } for i, poll in enumerate(polls)]
    events.append({
        "sequence": len(events) + 1,
        "event_id": "mcp-task-completed",
        "event_type": "task.completed",
        "occurred_at": NOW,
        "source": "service",
    })
    binding = {
        "binding_id": "g5-binding-001",
        "version": "0.2.0",
        "eis_task_id": task["task_id"],
        "eis_task_contract_ref": "urn:eis:task:" + task["task_id"],
        "service_id": "mcp-inspector-modern-tasks-fixture",
        "interface_type": "mcp_native",
        "protocol": "MCP Streamable HTTP",
        "protocol_revision": receipt["protocol_version"],
        "service_task_id": remote_id,
        "remote_status": "completed",
        "notification_mode": "polling",
        "events": events,
        "attempts": [{
            "attempt_id": attempt_id,
            "service_task_id": remote_id,
            **WORKER,
            "status": "succeeded",
            "started_at": NOW,
            "finished_at": NOW,
        }],
        "capabilities": {
            "tasks_extension": True,
            "polling": True,
            "notifications": False,
            "subscriptions": False,
            "cancellation": False,
            "durable_service_state": False,
            "restart_recovery": False,
            "produces_artifacts": True,
        },
        "idempotency": {
            "key": "g5-idempotency-" + task["task_id"],
            "scope": task["task_id"],
            "policy": "deduplicate",
        },
        "created_at": NOW,
        "current_attempt_id": attempt_id,
        "status_mapping": {
            "mapping_version": "eis-remote-map-0.1",
            "remote_status": "completed",
            "attempt_status": "succeeded",
            "mapping_rule_ref": "urn:eis:status-map:mcp-tasks-2026-07-28",
        },
        "input_bindings": input_bindings,
        "artifact_manifest_ref": "manifest:g5-manifest-001",
        "limitations": [
            "Synthetic public Inspector fixture; not a production provider.",
            "Fixture service durability and restart recovery are not claimed."
        ],
    }
    digest = hashlib.sha256(artifact).hexdigest()
    manifest = {
        "manifest_id": "g5-manifest-001",
        "version": "0.2.0",
        "created_at": NOW,
        "eis_task_id": task["task_id"],
        "service_task_id": remote_id,
        "attempt_id": attempt_id,
        "producer": {"service_id": "mcp-inspector-modern-tasks-fixture"},
        "input_bindings": input_bindings,
        "artifacts": [{
            "artifact_id": "g5-output-001",
            "name": "g5-result.json",
            "media_type": "application/json",
            "size_bytes": len(artifact),
            "sha256": digest,
            "uri": "artifact:g5-result.json",
            "role": "synthetic MCP task result",
            "limitations": ["Generated from the fixture's completed text result."]
        }],
        "execution": {
            "attempt_id": attempt_id,
            **WORKER,
        },
        "producer_assessment": "not_tested",
    }
    return binding, manifest, {"g5-output-001": artifact}

def main():
    endpoint = os.environ.get("EIS_G5_MCP_ENDPOINT", "http://127.0.0.1:3222/mcp")
    with tempfile.TemporaryDirectory(prefix="eis-g5-") as td:
        root = Path(td)
        db_path = root / "wood.sqlite3"
        task = task_contract()
        task_path = root / "task.json"
        receipt_path = root / "mcp-receipt.json"
        task_path.write_text(json.dumps(task, indent=2) + "\n")
        ledger = prepare_ledger(db_path, task)

        subprocess.run([
            "node", str(ROOT / "tests/mcp-conductor-g5/roundtrip.mjs"),
            endpoint, str(task_path), str(receipt_path)
        ], check=True, cwd=ROOT)
        receipt = json.loads(receipt_path.read_text())
        if receipt["eis_task_id"] != task["task_id"]:
            raise AssertionError("canonical EIS task identity changed")
        if receipt["remote_status"] != "completed":
            raise AssertionError("remote task not completed")
        artifact = base64.b64decode(receipt["artifact_base64"], validate=True)
        if len(artifact) != receipt["artifact_size_bytes"]:
            raise AssertionError("receipt artifact size mismatch")
        binding, manifest, artifacts = records_from_receipt(task, receipt, artifact)

        first = bind_specialist_result(task["task_id"], task, binding, manifest, artifacts, ledger)
        assert first["status"] == "VALIDATED_FOR_EXAMINATION", first
        assert first["eis_acceptance"] == "NOT_ISSUED"
        assert first["custody_checks"][0]["status"] == "PASS"
        assert ledger.verify_chain()["valid"]

        # Simulate a lost response after the ledger commit: resend the exact
        # same receipt. Conductor must return the prior result, not duplicate it.
        second = bind_specialist_result(task["task_id"], task, binding, manifest, artifacts, ledger)
        assert second["idempotent_replay"] is True
        events = ledger.task_events(task["task_id"])
        assert sum(e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED" for e in events) == 1

        # Close/reopen the SQLite ledger and replay the canonical snapshot.
        restarted = WoodLedger(str(db_path))
        replay = replay_task(task["task_id"], restarted)
        assert replay["ledger_integrity"]["valid"]
        assert restarted.verify_chain()["valid"]
        validation_events = [e for e in restarted.task_events(task["task_id"])
                             if e["event_type"] == "SPECIALIST_CONTRACT_VALIDATION"]
        assert validation_events[-1]["payload"]["service_task_id"] == receipt["service_task_id"]
        assert validation_events[-1]["payload"]["eis_acceptance"] == "NOT_ISSUED"

        report = {
            "test": "EIS-MCP-TO-CONDUCTOR-E2E-001",
            "status": "PASS",
            "scope": "synthetic MCP Inspector modern-Tasks fixture -> G4 adapter -> local SQLite WoodLedger",
            "task_id": task["task_id"],
            "service_task_id": receipt["service_task_id"],
            "protocol_version": receipt["protocol_version"],
            "remote_status": receipt["remote_status"],
            "poll_count": len(receipt["polls"]),
            "artifact_size_bytes": len(artifact),
            "artifact_sha256": hashlib.sha256(artifact).hexdigest(),
            "g4_status": first["status"],
            "lost_response_retry": "PASS_IDEMPOTENT_NO_DUPLICATE_RECEIPT",
            "restart_replay": "PASS",
            "ledger_integrity": restarted.verify_chain(),
            "eis_acceptance": "NOT_ISSUED",
            "mcp_trace": receipt["trace"],
            "limitations": [
                "Public synthetic Inspector fixture only; no external provider.",
                "Artifact bytes are handed off through a local receipt file, not fetched from a provider URI.",
                "No distributed leases, fencing, cancellation, push notifications, or durable service restart recovery.",
                "Local SQLite hash chain only; no signatures, external anchoring, EIS acceptance, or HOTL approval."
            ],
        }
        out = ROOT / "g5-evidence"
        out.mkdir(exist_ok=True)
        (out / "G5-E2E-RESULT.json").write_text(json.dumps(report, indent=2) + "\n")
        (out / "G5-MCP-RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n")
        print(json.dumps({k: report[k] for k in (
            "status", "task_id", "service_task_id", "remote_status", "poll_count",
            "artifact_sha256", "g4_status", "lost_response_retry", "restart_replay",
            "ledger_integrity", "eis_acceptance"
        )}, indent=2))

if __name__ == "__main__":
    main()
