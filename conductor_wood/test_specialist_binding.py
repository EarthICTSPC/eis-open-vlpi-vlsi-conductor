"""G4 integration tests against the existing SQLite WoodLedger."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from ledger import WoodLedger
from orchestrator import intake_and_evaluate, replay_task
from specialist_binding import bind_specialist_result

FIXTURE = Path("fixtures/shared-foundation-two-lowerings.json")
DATA = b'{"synthetic_result":true}'
DIGEST = hashlib.sha256(DATA).hexdigest()
NOW = "2026-12-24T14:00:00Z"


def make_task():
    return {
        "task_id": "G4-TASK-001",
        "inputs": [{
            "uri": "input:source.bin",
            "media_type": "application/octet-stream",
            "sha256": "a" * 64,
        }],
    }


def make_records(task=None, produces=True):
    task = task or make_task()
    binding = {
        "binding_id": "G4-BINDING-001",
        "version": "0.2.0",
        "eis_task_id": task["task_id"],
        "eis_task_contract_ref": "https://example.invalid/task-contract",
        "service_id": "synthetic-mcp-service",
        "interface_type": "mcp_native",
        "service_task_id": "remote-task-001",
        "remote_status": "completed",
        "notification_mode": "polling",
        "events": [{
            "sequence": 41,
            "event_id": "remote-event-41",
            "event_type": "task.completed",
            "occurred_at": NOW,
            "source": "service",
        }],
        "attempts": [{
            "attempt_id": "attempt-001",
            "service_task_id": "remote-task-001",
            "worker_id": "worker-001",
            "worker_version": "0.1.0",
            "status": "succeeded",
            "started_at": NOW,
            "finished_at": NOW,
        }],
        "capabilities": {
            "tasks_extension": True,
            "polling": True,
            "notifications": False,
            "subscriptions": False,
            "cancellation": True,
            "durable_service_state": True,
            "restart_recovery": True,
            "produces_artifacts": produces,
        },
        "idempotency": {
            "key": "g4-idem-001",
            "scope": task["task_id"],
            "policy": "deduplicate",
        },
        "created_at": NOW,
        "current_attempt_id": "attempt-001",
        "status_mapping": {
            "mapping_version": "eis-remote-map-0.1",
            "remote_status": "completed",
            "attempt_status": "succeeded",
            "mapping_rule_ref": "https://example.invalid/status-map",
        },
        "input_bindings": [{
            "artifact_id": "input:source.bin",
            "sha256": "a" * 64,
        }],
    }
    manifest = None
    artifact_bytes = None
    if produces:
        binding["artifact_manifest_ref"] = "manifest:manifest-001"
        manifest = {
            "manifest_id": "manifest-001",
            "version": "0.2.0",
            "created_at": NOW,
            "eis_task_id": task["task_id"],
            "service_task_id": "remote-task-001",
            "attempt_id": "attempt-001",
            "producer": {"service_id": "synthetic-mcp-service"},
            "input_bindings": [{
                "artifact_id": "input:source.bin",
                "sha256": "a" * 64,
            }],
            "artifacts": [{
                "artifact_id": "output-001",
                "name": "result.json",
                "media_type": "application/json",
                "size_bytes": len(DATA),
                "sha256": DIGEST,
                "uri": "artifact:result.json",
            }],
            "execution": {
                "attempt_id": "attempt-001",
                "worker_id": "worker-001",
                "worker_version": "0.1.0",
            },
        }
        artifact_bytes = {"output-001": DATA}
    else:
        binding["capabilities"]["produces_artifacts"] = False
        binding["input_bindings"] = []
        task = {"task_id": task["task_id"], "inputs": []}
    return task, binding, manifest, artifact_bytes


class G4SpecialistBindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name) / "wood.sqlite3")
        self.ledger = WoodLedger(self.db_path)
        fixture = json.loads(FIXTURE.read_text())
        self.task, self.binding, self.manifest, self.artifact_bytes = make_records()
        fixture["specialist_task"] = self.task
        intake_and_evaluate(self.task["task_id"], fixture, self.ledger)

    def tearDown(self):
        self.tmp.cleanup()

    def submit(self, binding=None, manifest="default", artifact_bytes="default"):
        if manifest == "default":
            manifest = self.manifest
        if artifact_bytes == "default":
            artifact_bytes = self.artifact_bytes
        return bind_specialist_result(
            self.task["task_id"], self.task, binding or self.binding,
            manifest, artifact_bytes, self.ledger
        )

    def test_01_valid_submission_binds_task_attempt_and_verified_artifact(self):
        result = self.submit()
        self.assertEqual(result["status"], "VALIDATED_FOR_EXAMINATION")
        self.assertEqual(result["eis_acceptance"], "NOT_ISSUED")
        self.assertEqual(result["custody_checks"][0]["status"], "PASS")
        events = self.ledger.task_events(self.task["task_id"])
        self.assertIn("SPECIALIST_SUBMISSION_RECEIVED", [e["event_type"] for e in events])
        self.assertIn("SPECIALIST_ARTIFACT_CUSTODY", [e["event_type"] for e in events])
        self.assertTrue(self.ledger.verify_chain()["valid"])

    def test_02_producer_cannot_supply_eis_acceptance(self):
        bad = copy.deepcopy(self.manifest)
        bad["eis_acceptance"] = "accepted"
        result = self.submit(manifest=bad)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("MANIFEST:", " ".join(result["reason_codes"]))
        self.assertEqual(result["eis_acceptance"], "NOT_ISSUED")

    def test_03_attempt_and_manifest_identity_mismatch_rejected(self):
        bad = copy.deepcopy(self.manifest)
        bad["attempt_id"] = "other-attempt"
        result = self.submit(manifest=bad)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("MANIFEST_ATTEMPT_ID_MISMATCH", result["reason_codes"])

    def test_04_artifact_bytes_are_independently_hashed_and_mismatch_rejected(self):
        result = self.submit(artifact_bytes={"output-001": b'{"forged":true}'})
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("ARTIFACT_BYTES_DIGEST_OR_SIZE_MISMATCH", result["reason_codes"])

    def test_05_missing_artifact_bytes_is_inconclusive_not_acceptance(self):
        result = self.submit(artifact_bytes={})
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["eis_acceptance"], "NOT_ISSUED")

    def test_06_same_binding_and_payload_is_idempotent(self):
        first = self.submit()
        before = len([e for e in self.ledger.task_events(self.task["task_id"])
                      if e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED"])
        second = self.submit()
        after = len([e for e in self.ledger.task_events(self.task["task_id"])
                     if e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED"])
        self.assertEqual(first["submission_sha256"], second["submission_sha256"])
        self.assertTrue(second["idempotent_replay"])
        self.assertEqual(before, 1)
        self.assertEqual(after, 1)

    def test_07_same_binding_id_with_changed_payload_rejected(self):
        self.submit()
        changed = copy.deepcopy(self.binding)
        changed["remote_status"] = "failed"
        result = self.submit(binding=changed)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("BINDING_ID_REUSED_WITH_DIFFERENT_SUBMISSION", result["reason_codes"])

    def test_08_remote_and_conductor_event_sequences_remain_separate(self):
        result = self.submit()
        received = [e for e in self.ledger.task_events(self.task["task_id"])
                    if e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED"][0]
        self.assertEqual(received["payload"]["remote_event_sequences"], [41])
        self.assertNotIn("conductor_sequence", received["payload"])
        self.assertIsInstance(received["event_id"], int)
        self.assertNotEqual(received["event_id"], 41)

    def test_09_retry_after_missing_bytes_rechecks_custody_without_redelivery(self):
        first = self.submit(artifact_bytes={})
        self.assertEqual(first["status"], "INCONCLUSIVE")
        second = self.submit(artifact_bytes=self.artifact_bytes)
        self.assertEqual(second["status"], "VALIDATED_FOR_EXAMINATION")
        received = [e for e in self.ledger.task_events(self.task["task_id"])
                    if e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED"]
        self.assertEqual(len(received), 1)

    def test_10_no_artifact_task_can_bind_without_manifest(self):
        task, binding, manifest, artifacts = make_records(produces=False)
        task["task_id"] = "G4-NO-ARTIFACT"
        binding["eis_task_id"] = "G4-NO-ARTIFACT"
        binding["idempotency"]["scope"] = "G4-NO-ARTIFACT"
        fixture = json.loads(FIXTURE.read_text())
        fixture["specialist_task"] = task
        intake_and_evaluate("G4-NO-ARTIFACT", fixture, self.ledger)
        result = bind_specialist_result("G4-NO-ARTIFACT", task, binding, manifest, artifacts, self.ledger)
        self.assertEqual(result["status"], "VALIDATED_FOR_EXAMINATION")

    def test_11_submission_requires_task_contract_in_canonical_snapshot(self):
        with self.assertRaisesRegex(ValueError, "TASK_CONTRACT_NOT_BOUND_TO_CANONICAL_SNAPSHOT"):
            bind_specialist_result("G4-TASK-001", {"task_id": "G4-TASK-001", "inputs": []},
                                   self.binding, self.manifest, self.artifact_bytes, self.ledger)

    def test_12_remote_status_mapping_mismatch_rejected(self):
        bad = copy.deepcopy(self.binding)
        bad["status_mapping"]["attempt_status"] = "failed"
        result = self.submit(binding=bad)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("REMOTE_STATUS_MAPPING_NOT_PERMITTED", result["reason_codes"])

    def test_13_specialist_validation_does_not_issue_or_change_machine_verdict(self):
        before = [e["payload"]["verdict_id"] for e in self.ledger.task_events(self.task["task_id"])
                  if e["event_type"] == "CONDUCTOR_MACHINE_VERDICT"]
        result = self.submit()
        replay = replay_task(self.task["task_id"], self.ledger)
        after = [e["payload"]["verdict_id"] for e in self.ledger.task_events(self.task["task_id"])
                 if e["event_type"] == "CONDUCTOR_MACHINE_VERDICT"]
        self.assertEqual(result["eis_acceptance"], "NOT_ISSUED")
        self.assertEqual(before, after)
        self.assertEqual(before, [v["verdict_id"] for v in replay["verdicts"]])

    def test_14_restart_replay_preserves_binding_and_ledger_integrity(self):
        first = self.submit()
        restarted = WoodLedger(self.db_path)
        replay = replay_task(self.task["task_id"], restarted)
        second = bind_specialist_result(
            self.task["task_id"], self.task, self.binding, self.manifest,
            self.artifact_bytes, restarted
        )
        self.assertTrue(restarted.verify_chain()["valid"])
        self.assertEqual(first["submission_sha256"], second["submission_sha256"])
        self.assertTrue(second["idempotent_replay"])
        self.assertEqual(first["status"], "VALIDATED_FOR_EXAMINATION")
        self.assertEqual(len(replay["verdicts"]), 2)

    def test_15_malformed_untrusted_structure_is_rejected_without_crash(self):
        bad = copy.deepcopy(self.binding)
        bad["attempts"] = None
        result = self.submit(binding=bad)
        self.assertEqual(result["status"], "REJECTED")
        self.assertTrue(any(code.startswith("SIDECAR:") for code in result["reason_codes"]))

    def test_16_scoped_idempotency_deduplicates_across_binding_ids(self):
        first = self.submit()
        alternate = copy.deepcopy(self.binding)
        alternate["binding_id"] = "G4-BINDING-RETRY-ALIAS"
        second = self.submit(binding=alternate)
        received = [e for e in self.ledger.task_events(self.task["task_id"])
                    if e["event_type"] == "SPECIALIST_SUBMISSION_RECEIVED"]
        self.assertEqual(len(received), 1)
        self.assertTrue(second["idempotent_replay"])
        self.assertEqual(first["status"], second["status"])

    def test_17_scoped_idempotency_key_conflict_rejected_across_binding_ids(self):
        self.submit()
        alternate = copy.deepcopy(self.binding)
        alternate["binding_id"] = "G4-BINDING-CONFLICT"
        alternate["remote_status"] = "failed"
        result = self.submit(binding=alternate)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("IDEMPOTENCY_KEY_REUSED_WITH_DIFFERENT_SUBMISSION", result["reason_codes"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
