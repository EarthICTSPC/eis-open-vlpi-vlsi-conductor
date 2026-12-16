"""Durability, process concurrency, and authority tests for SQLite Conductor."""
import multiprocessing as mp
import tempfile
import unittest
from pathlib import Path

from conductor_durable import ConductorError, DurableConductor


def claim_worker(database: str, key: str, barrier, output) -> None:
    store = DurableConductor(database)
    barrier.wait(timeout=10)
    output.put(store.claim_side_effect(key, {"operation": "fixture", "target": "artifact-1"}))


class DurableConductorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.temp.name) / "conductor.sqlite3")
        self.store = DurableConductor(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_task_attempt_result_and_decision_survive_reopen(self):
        self.store.create_task("T-RESTART", 1)
        self.store.lease_attempt("T-RESTART", "A1", "worker-1")
        self.assertEqual(self.store.record_result("T-RESTART", "A1", {"status": "SUCCEEDED"}), "RESULT_RECORDED")
        self.assertEqual(self.store.decide("T-RESTART", "A1", "sha256-test-evaluator", True), "ACCEPT")
        reopened = DurableConductor(self.db)
        state = reopened.snapshot("T-RESTART")
        self.assertEqual(state["state"], "ACCEPTED")
        self.assertEqual(state["decision"]["evaluator_id"], "sha256-test-evaluator")
        self.assertEqual([e["event_type"] for e in state["events"]],
                         ["TASK_CREATED", "ATTEMPT_LEASED", "RESULT_RECORDED", "ACCEPTANCE_DECIDED"])

    def test_worker_success_does_not_self_accept(self):
        self.store.create_task("T-AUTHORITY", 1)
        self.store.lease_attempt("T-AUTHORITY", "A1", "worker")
        self.store.record_result("T-AUTHORITY", "A1", {"status": "SUCCEEDED", "acceptance_pass": True})
        self.assertEqual(self.store.snapshot("T-AUTHORITY")["state"], "READY")
        self.assertIsNone(self.store.snapshot("T-AUTHORITY")["decision"])

    def test_identical_duplicate_result_is_noop_conflict_rejected(self):
        self.store.create_task("T-DUP", 1)
        self.store.lease_attempt("T-DUP", "A1", "worker")
        result = {"status": "INCONCLUSIVE", "value": 7}
        self.assertEqual(self.store.record_result("T-DUP", "A1", result), "RESULT_RECORDED")
        self.assertEqual(self.store.record_result("T-DUP", "A1", result), "DUPLICATE_NOOP")
        with self.assertRaisesRegex(ConductorError, "conflicting duplicate"):
            self.store.record_result("T-DUP", "A1", {"status": "INCONCLUSIVE", "value": 8})

    def test_attempt_concurrency_limit_atomic(self):
        self.store.create_task("T-LIMIT", 1)
        self.store.lease_attempt("T-LIMIT", "A1", "worker")
        with self.assertRaisesRegex(ConductorError, "concurrency budget"):
            self.store.lease_attempt("T-LIMIT", "A2", "worker")

    def test_two_processes_race_for_same_side_effect_key(self):
        barrier = mp.Barrier(2)
        output = mp.Queue()
        workers = [
            mp.Process(target=claim_worker, args=(self.db, "publish:artifact-1", barrier, output))
            for _ in range(2)
        ]
        for process in workers:
            process.start()
        claims = [output.get(timeout=15) for _ in workers]
        for process in workers:
            process.join(timeout=15)
            self.assertEqual(process.exitcode, 0)
        self.assertEqual(sorted(claims), [False, True])

    def test_idempotency_key_cannot_be_reused_for_different_request(self):
        self.assertTrue(self.store.claim_side_effect("key-1", {"op": "publish", "id": "x"}))
        with self.assertRaisesRegex(ConductorError, "different request"):
            self.store.claim_side_effect("key-1", {"op": "delete", "id": "x"})

    def test_side_effect_completion_is_explicit(self):
        self.assertTrue(self.store.claim_side_effect("key-2", {"op": "fixture"}))
        self.store.complete_side_effect("key-2")
        with self.assertRaisesRegex(ConductorError, "not claimable"):
            self.store.complete_side_effect("key-2")

    def test_lifecycle_events_are_append_only(self):
        self.store.create_task("T-EVENT", 1)
        import sqlite3
        with sqlite3.connect(self.db) as db:
            with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
                db.execute("UPDATE events SET event_type='ALTERED' WHERE task_id='T-EVENT'")


if __name__ == "__main__":
    unittest.main(verbosity=2)
