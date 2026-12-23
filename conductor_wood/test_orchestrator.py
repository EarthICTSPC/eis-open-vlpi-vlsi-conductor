"""Task intake, immutable snapshot, deterministic verdict and ledger-chain tests."""
import copy, json, sqlite3, tempfile, unittest
from pathlib import Path
from ledger import WoodLedger
from orchestrator import intake_and_evaluate
from runtime import ACCEPT, INCONCLUSIVE, REJECT

FIXTURE = Path(__file__).parent / "fixtures" / "shared-foundation-two-lowerings.json"

class WoodOrchestrationTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads(FIXTURE.read_text())

    def test_intake_snapshots_and_records_independent_verdicts(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = WoodLedger(str(Path(d) / "wood.sqlite3"))
            result = intake_and_evaluate("TASK-001", self.graph, ledger)
            got = {v["lowering_id"]: v["verdict"] for v in result["verdicts"]}
            self.assertEqual(got, {"SYNTH-LOWERING-A": ACCEPT, "SYNTH-LOWERING-B": INCONCLUSIVE})
            self.assertTrue(result["ledger_integrity"]["valid"])
            kinds = [x["event_type"] for x in ledger.events()]
            self.assertEqual(kinds, ["TASK_SNAPSHOT_ACCEPTED", "TASK_ACCEPTED", "TASK_EVALUATION_STARTED",
                                     "CONDUCTOR_MACHINE_VERDICT", "CONDUCTOR_MACHINE_VERDICT",
                                     "TASK_RECONCILED", "TASK_COMPLETED"])

    def test_public_only_denial_precedes_any_ledger_write_or_worker_call(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = WoodLedger(str(Path(d) / "wood.sqlite3"))
            private = copy.deepcopy(self.graph); private["scope"] = "CLOSED"
            called = []
            with self.assertRaisesRegex(ValueError, "PUBLIC_ONLY_POLICY_VIOLATION"):
                intake_and_evaluate("TASK-002", private, ledger, lambda g: called.append(g))
            self.assertEqual(called, [])
            self.assertEqual(ledger.events(), [])

    def test_snapshot_is_detached_from_later_caller_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = WoodLedger(str(Path(d) / "wood.sqlite3"))
            result = intake_and_evaluate("TASK-003", self.graph, ledger)
            self.graph["foundation"]["state"] = "REVOKED"
            snapshot = json.loads(ledger.events()[0]["payload"]["snapshot_json"])
            self.assertEqual(snapshot["foundation"]["state"], "ACCEPTED")
            self.assertEqual(result["snapshot_sha256"], ledger.events()[0]["payload"]["snapshot_sha256"])

    def test_worker_claim_does_not_change_machine_verdict(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = WoodLedger(str(Path(d) / "wood.sqlite3"))
            result = intake_and_evaluate("TASK-004", self.graph, ledger,
                                         lambda g: {"verdict": "ACCEPT", "status": "SUCCESS"})
            self.assertEqual(result["verdicts"][1]["verdict"], INCONCLUSIVE)
            self.assertTrue(any(x["event_type"] == "UNTRUSTED_WORKER_RESULT" for x in ledger.events()))

    def test_deterministic_verdict_ids_for_same_snapshot(self):
        outputs = []
        for i in range(2):
            with tempfile.TemporaryDirectory() as d:
                ledger = WoodLedger(str(Path(d) / "wood.sqlite3"))
                outputs.append(intake_and_evaluate("TASK-SAME", self.graph, ledger)["verdicts"])
        self.assertEqual([x["verdict_id"] for x in outputs[0]], [x["verdict_id"] for x in outputs[1]])

    def test_worker_exception_is_recorded_and_verdict_still_generated(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = WoodLedger(str(Path(d) / "wood.sqlite3"))
            def fail(_): raise RuntimeError("synthetic worker failure")
            result = intake_and_evaluate("TASK-005", self.graph, ledger, fail)
            self.assertEqual(result["verdicts"][0]["verdict"], ACCEPT)
            self.assertTrue(any(event["event_type"] == "UNTRUSTED_WORKER_RESULT" for event in ledger.events()))

    def test_hash_chain_detects_payload_tampering(self):
        with tempfile.TemporaryDirectory() as d:
            database = str(Path(d) / "wood.sqlite3")
            ledger = WoodLedger(database)
            intake_and_evaluate("TASK-006", self.graph, ledger)
            with sqlite3.connect(database) as raw:
                raw.execute("DROP TRIGGER events_no_update")
                raw.execute("UPDATE events SET payload_json='{}' WHERE event_id=1")
            check = ledger.verify_chain()
            self.assertFalse(check["valid"])
            self.assertEqual(check["reason"], "PAYLOAD_HASH_MISMATCH")

if __name__ == "__main__":
    unittest.main(verbosity=2)
