"""G5.1 adversarial recovery/custody tests; all remote services are synthetic."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "conductor_wood"))

from ledger import WoodLedger
from recovery import (begin_remote_create, mark_remote_create_ambiguous,
                      reconcile_remote_task, record_remote_task_observed)
from run_g5_e2e import TASK_ID, task_contract, prepare_ledger, records_from_receipt
from specialist_binding import bind_specialist_result


@contextmanager
def sqlite_connection(path: str):
    db = sqlite3.connect(path, timeout=10)
    try:
        with db:
            yield db
    finally:
        db.close()


class DurableSyntheticService:
    """SQLite-backed stand-in, not an MCP protocol server or provider."""
    def __init__(self, path: Path):
        self.path = str(path)
        with sqlite_connection(self.path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS tasks(
                task_id TEXT PRIMARY KEY, idempotency_key TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL, result BLOB)""")

    def create_task(self, key: str) -> tuple[str, bool]:
        with sqlite_connection(self.path) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT task_id FROM tasks WHERE idempotency_key=?", (key,)).fetchone()
            if row:
                return row[0], False
            task_id = "remote-" + hashlib.sha256(key.encode()).hexdigest()[:24]
            db.execute("INSERT INTO tasks VALUES(?,?,?,?)",
                       (task_id, key, "working", None))
            return task_id, True

    def complete(self, task_id: str, result: bytes) -> None:
        with sqlite_connection(self.path) as db:
            db.execute("UPDATE tasks SET status='completed', result=? WHERE task_id=?",
                       (result, task_id))

    def get(self, task_id: str):
        with sqlite_connection(self.path) as db:
            row = db.execute("SELECT task_id,status,result FROM tasks WHERE task_id=?",
                             (task_id,)).fetchone()
        return None if row is None else {"task_id": row[0], "status": row[1], "result": row[2]}

    def task_count(self) -> int:
        with sqlite_connection(self.path) as db:
            return db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]


class G51RecoveryCustodyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="eis-g51-")
        self.root = Path(self.tmp.name)
        self.db = self.root / "conductor.sqlite"
        self.service_db = self.root / "service.sqlite"
        self.task_id = TASK_ID
        self.attempt = "g51-attempt-001"
        self.key = "eis:" + self.task_id + ":" + self.attempt
        self.ledger = WoodLedger(str(self.db))
        begin_remote_create(self.ledger, self.task_id, self.attempt, self.key)
        self.service = DurableSyntheticService(self.service_db)

    def tearDown(self):
        self.tmp.cleanup()

    def test_duplicate_remote_delivery_deduplicates_only_with_service_idempotency(self):
        first, created1 = self.service.create_task(self.key)
        second, created2 = self.service.create_task(self.key)
        self.assertTrue(created1)
        self.assertFalse(created2)
        self.assertEqual(first, second)
        self.assertEqual(self.service.task_count(), 1)

    def test_lost_create_response_reconciles_by_reusing_same_idempotency_key(self):
        remote_id, created = self.service.create_task(self.key)
        self.assertTrue(created)
        mark_remote_create_ambiguous(self.ledger, self.task_id, self.attempt,
                                     "synthetic response dropped after service commit")
        outcome = reconcile_remote_task(self.ledger, self.task_id, self.attempt, None)
        self.assertEqual(outcome["status"], "INCONCLUSIVE")
        self.assertFalse(outcome["automatic_retry_permitted"])
        retry_id, retry_created = self.service.create_task(self.key)
        self.assertFalse(retry_created)
        self.assertEqual(remote_id, retry_id)
        observed = record_remote_task_observed(self.ledger, self.task_id, self.attempt, retry_id)
        self.assertEqual(observed["status"], "OBSERVED")
        self.assertEqual(self.service.task_count(), 1)

    def test_lost_response_without_service_idempotency_fails_closed(self):
        mark_remote_create_ambiguous(self.ledger, self.task_id, self.attempt,
                                     "service has no documented idempotency contract")
        outcome = reconcile_remote_task(self.ledger, self.task_id, self.attempt, None)
        self.assertEqual(outcome["status"], "INCONCLUSIVE")
        self.assertFalse(outcome["automatic_retry_permitted"])
        self.assertEqual(self.service.task_count(), 0)

    def test_crash_after_remote_create_before_ledger_binding_recovers_from_durable_journal(self):
        remote_id, _ = self.service.create_task(self.key)
        journal_path = self.root / "client-journal.json"
        journal_path.write_text(json.dumps({
            "task_id": self.task_id, "attempt_id": self.attempt,
            "idempotency_key": self.key, "service_task_id": remote_id,
        }) + "\\n")
        # Simulate process death: discard the in-memory state, reload the
        # journal bytes from disk, and open a fresh Conductor ledger object.
        journal = json.loads(journal_path.read_text())
        restarted = WoodLedger(str(self.db))
        outcome = reconcile_remote_task(restarted, self.task_id, self.attempt, journal)
        self.assertEqual(outcome["status"], "RECONCILED")
        self.assertEqual(outcome["source"], "DURABLE_CLIENT_JOURNAL")
        self.assertEqual(outcome["service_task_id"], remote_id)
        self.assertTrue(restarted.verify_chain()["valid"])

    def test_crash_without_durable_remote_id_is_inconclusive_not_recreated(self):
        remote_id, _ = self.service.create_task(self.key)
        mark_remote_create_ambiguous(self.ledger, self.task_id, self.attempt,
                                     "crash before remote ID was durably recorded")
        restarted = WoodLedger(str(self.db))
        outcome = reconcile_remote_task(restarted, self.task_id, self.attempt, None)
        self.assertEqual(outcome["status"], "INCONCLUSIVE")
        self.assertFalse(outcome["automatic_retry_permitted"])
        self.assertEqual(self.service.task_count(), 1)
        self.assertIsNotNone(self.service.get(remote_id))

    def test_remote_task_survives_service_process_restart_and_same_handle_poll(self):
        remote_id, _ = self.service.create_task(self.key)
        self.service.complete(remote_id, b"synthetic-result")
        restarted_service = DurableSyntheticService(self.service_db)
        observed = restarted_service.get(remote_id)
        self.assertEqual(observed["task_id"], remote_id)
        self.assertEqual(observed["status"], "completed")
        self.assertEqual(observed["result"], b"synthetic-result")

    def test_journal_identity_mismatch_is_rejected(self):
        outcome = reconcile_remote_task(
            self.ledger, self.task_id, self.attempt,
            {"task_id": self.task_id, "attempt_id": "other-attempt",
             "idempotency_key": self.key, "service_task_id": "remote-wrong"}
        )
        self.assertEqual(outcome["status"], "REJECTED")
        self.assertEqual(outcome["reason"], "JOURNAL_IDENTITY_MISMATCH")

    def test_journal_conflicting_with_already_recorded_remote_id_is_rejected(self):
        record_remote_task_observed(self.ledger, self.task_id, self.attempt, "remote-ledger")
        outcome = reconcile_remote_task(
            self.ledger, self.task_id, self.attempt,
            {"task_id": self.task_id, "attempt_id": self.attempt,
             "idempotency_key": self.key, "service_task_id": "remote-journal"}
        )
        self.assertEqual(outcome["status"], "REJECTED")
        self.assertEqual(outcome["reason"], "JOURNAL_LEDGER_IDENTITY_CONFLICT")

    def test_journal_with_wrong_idempotency_key_is_rejected(self):
        outcome = reconcile_remote_task(
            self.ledger, self.task_id, self.attempt,
            {"task_id": self.task_id, "attempt_id": self.attempt,
             "idempotency_key": "wrong-key", "service_task_id": "remote-wrong"}
        )
        self.assertEqual(outcome["status"], "REJECTED")
        self.assertEqual(outcome["reason"], "JOURNAL_IDENTITY_MISMATCH")

    def test_conflicting_remote_task_ids_are_rejected(self):
        record_remote_task_observed(self.ledger, self.task_id, self.attempt, "remote-one")
        with self.assertRaises(ValueError):
            record_remote_task_observed(self.ledger, self.task_id, self.attempt, "remote-two")

    def test_corrupted_artifact_from_mcp_result_is_rejected_by_g4_custody(self):
        task = task_contract()
        graph_path = ROOT / "conductor_wood/fixtures/shared-foundation-two-lowerings.json"
        graph = json.loads(graph_path.read_text())
        graph["specialist_task"] = task
        intake = WoodLedger(str(self.root / "custody.sqlite"))
        from orchestrator import intake_and_evaluate
        intake_and_evaluate(task["task_id"], graph, intake)
        original = b'{"synthetic":"mcp-result"}\n'
        receipt = {"service_task_id": "remote-corrupt-fixture",
                   "protocol_version": "2026-07-28"}
        binding, manifest, artifacts = records_from_receipt(task, receipt, original)
        tampered = dict(artifacts)
        tampered["g5-output-001"] = original + b"tampered"
        result = bind_specialist_result(task["task_id"], task, binding, manifest, tampered, intake)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("ARTIFACT_BYTES_DIGEST_OR_SIZE_MISMATCH", result["reason_codes"])
        self.assertEqual(result["eis_acceptance"], "NOT_ISSUED")
        self.assertTrue(intake.verify_chain()["valid"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
