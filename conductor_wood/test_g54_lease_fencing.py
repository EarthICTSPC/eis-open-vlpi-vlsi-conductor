"""G5.4 concurrent lease/fencing adversarial tests (synthetic receiver)."""
import json
import multiprocessing
import os
import sqlite3
import shutil
import tempfile
import unittest
from leases import acquire_lease, renew_lease, release_lease, fenced_remote_create, inspect_lease_state

def _competing_worker(database, task_id, worker_id, barrier, result_queue):
    barrier.wait(timeout=15)
    result_queue.put(acquire_lease(database, task_id, worker_id, 1000, 100))


class G54LeaseFencingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "g54.sqlite")
        self.task = "EIS-G54-SHARED-TASK-001"
        self.key = "eis-g54-idempotency-001"

    def tearDown(self):
        os.makedirs("g54-evidence", exist_ok=True)
        stem = self.id().split(".")[-1]
        try:
            state = inspect_lease_state(self.db, self.task)
            shutil.copy2(self.db, os.path.join("g54-evidence", stem + ".sqlite"))
            summary = {
                "test": self.id(),
                "chain": state["chain"],
                "event_types": [event["event_type"] for event in state["events"]],
                "remote_task": state["remote_task"],
                "lease": state["lease"],
            }
        except sqlite3.OperationalError as exc:
            summary = {"test": self.id(), "evidence_error": str(exc)}
        with open(os.path.join("g54-evidence", stem + ".json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, sort_keys=True, indent=2)
        self.tmp.cleanup()

    def test_two_workers_race_only_one_lease_granted(self):
        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(2)
        results = ctx.Queue()
        workers = [
            ctx.Process(target=_competing_worker,
                        args=(self.db, self.task, worker, barrier, results))
            for worker in ("worker-A", "worker-B")
        ]
        for worker in workers:
            worker.start()
        a, b = results.get(timeout=20), results.get(timeout=20)
        for worker in workers:
            worker.join(timeout=20)
            self.assertEqual(worker.exitcode, 0)
        self.assertEqual(sorted([a["status"], b["status"]]), ["ACQUIRED", "LEASE_HELD"])
        self.assertEqual(sum(x["status"] == "ACQUIRED" for x in (a,b)), 1)
        self.assertTrue(inspect_lease_state(self.db, self.task)["chain"]["valid"])

    def test_expiry_takeover_fences_stale_worker_and_deduplicates_create(self):
        a = acquire_lease(self.db, self.task, "worker-A", 1000, 100)
        token_a = a["fencing_token"]
        first = fenced_remote_create(self.db, self.task, "worker-A", token_a, self.key, 1050)
        duplicate = fenced_remote_create(self.db, self.task, "worker-A", token_a, self.key, 1060)
        self.assertEqual(first["status"], "CREATED")
        self.assertEqual(duplicate["status"], "DEDUPLICATED")
        self.assertEqual(first["remote_task_id"], duplicate["remote_task_id"])
        b = acquire_lease(self.db, self.task, "worker-B", 1200, 200)
        self.assertEqual(b["status"], "ACQUIRED")
        self.assertGreater(b["fencing_token"], token_a)
        stale = fenced_remote_create(self.db, self.task, "worker-A", token_a, self.key, 1210)
        self.assertEqual(stale, {"status":"REJECTED","reason":"STALE_OR_EXPIRED_FENCING_TOKEN"})
        takeover_retry = fenced_remote_create(self.db, self.task, "worker-B", b["fencing_token"], self.key, 1220)
        self.assertEqual(takeover_retry["status"], "DEDUPLICATED")
        self.assertEqual(takeover_retry["remote_task_id"], first["remote_task_id"])
        self.assertEqual(renew_lease(self.db,self.task,"worker-A",token_a,1230,100)["status"],"REJECTED")
        self.assertEqual(release_lease(self.db,self.task,"worker-A",token_a,1230)["status"],"REJECTED")
        state = inspect_lease_state(self.db, self.task)
        self.assertEqual(state["remote_task"]["remote_task_id"], first["remote_task_id"])
        self.assertTrue(state["chain"]["valid"])
        self.assertEqual(state["chain"]["event_count"], 3)

    def test_current_worker_can_renew_but_expired_lease_cannot(self):
        a = acquire_lease(self.db, self.task, "worker-A", 1000, 100)
        renewed = renew_lease(self.db,self.task,"worker-A",a["fencing_token"],1050,200)
        expired = renew_lease(self.db,self.task,"worker-A",a["fencing_token"],1300,200)
        self.assertEqual(renewed["status"],"RENEWED")
        self.assertEqual(expired["status"],"REJECTED")
        self.assertTrue(inspect_lease_state(self.db,self.task)["chain"]["valid"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
