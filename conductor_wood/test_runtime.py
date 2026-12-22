"""Positive and adversarial tests for the public-only Wood reference loop."""
import copy
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from runtime import ACCEPT, INCONCLUSIVE, REJECT, dispatch_public_task, evaluate_all, evaluate_lowering
from ledger import WoodLedger

FIXTURE = Path(__file__).parent / "fixtures" / "shared-foundation-two-lowerings.json"


class WoodRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads(FIXTURE.read_text())

    def test_shared_foundation_independent_verdicts(self):
        results = {x["lowering_id"]: x["verdict"] for x in evaluate_all(self.graph)}
        self.assertEqual(results["SYNTH-LOWERING-A"], ACCEPT)
        self.assertEqual(results["SYNTH-LOWERING-B"], INCONCLUSIVE)

    def test_non_public_scope_rejected(self):
        graph = copy.deepcopy(self.graph)
        graph["scope"] = "CLOSED"
        called = []
        with self.assertRaisesRegex(ValueError, "PUBLIC_ONLY_POLICY_VIOLATION"):
            dispatch_public_task(graph, lambda x: called.append(x))
        self.assertEqual(called, [])

    def test_worker_verdict_is_ignored(self):
        graph = copy.deepcopy(self.graph)
        graph["lowerings"][0]["worker_verdict"] = "ACCEPT"
        self.assertEqual(evaluate_lowering(graph, "SYNTH-LOWERING-B")["verdict"], INCONCLUSIVE)

    def test_private_rejected_before_dispatch(self):
        graph = copy.deepcopy(self.graph)
        graph["lift"]["classification"] = "PRIVATE"
        called = []
        with self.assertRaisesRegex(ValueError, "PUBLIC_ONLY_POLICY_VIOLATION"):
            dispatch_public_task(graph, lambda x: called.append(x))
        self.assertEqual(called, [])

    def test_unknown_artifact_classification_rejected_before_dispatch(self):
        graph = copy.deepcopy(self.graph)
        graph["lift"]["artifact_ref"] = "SYNTH-OPAQUE"
        called = []
        with self.assertRaisesRegex(ValueError, "PUBLIC_ONLY_POLICY_VIOLATION"):
            dispatch_public_task(graph, lambda x: called.append(x))
        self.assertEqual(called, [])

    def test_theorem_statement_drift_rejects(self):
        graph = copy.deepcopy(self.graph)
        graph["lift"]["obligations"][0]["statement_sha256"] = "f" * 64
        result = evaluate_lowering(graph, "SYNTH-LOWERING-A")
        self.assertEqual(result["verdict"], REJECT)
        self.assertIn("THEOREM_STATEMENT_DIGEST_MISMATCH", result["reason_codes"])

    def test_assumption_drift_rejects(self):
        graph = copy.deepcopy(self.graph)
        graph["lift"]["obligations"][0]["assumption_set_sha256"] = "f" * 64
        self.assertEqual(evaluate_lowering(graph, "SYNTH-LOWERING-A")["verdict"], REJECT)

    def test_missing_applicability_is_inconclusive(self):
        graph = copy.deepcopy(self.graph)
        del graph["foundation"]["theorems"][0]["applicability"]
        self.assertEqual(evaluate_lowering(graph, "SYNTH-LOWERING-A")["verdict"], INCONCLUSIVE)

    def test_wrong_embodiment_rejects(self):
        graph = copy.deepcopy(self.graph)
        graph["lowerings"][0]["embodiment_sha256"] = "f" * 64
        self.assertEqual(evaluate_lowering(graph, "SYNTH-LOWERING-A")["verdict"], REJECT)

    def test_omitted_obligation_rejects(self):
        graph = copy.deepcopy(self.graph)
        graph["lowerings"][0]["mapped_obligation_ids"] = ["OBL-ENERGY"]
        self.assertEqual(evaluate_lowering(graph, "SYNTH-LOWERING-A")["verdict"], REJECT)

    def test_superseded_foundation_rejects_new_lowering(self):
        graph = copy.deepcopy(self.graph)
        graph["foundation"]["state"] = "SUPERSEDED"
        self.assertEqual(evaluate_lowering(graph, "SYNTH-LOWERING-A")["verdict"], REJECT)

    def test_revoked_foundation_rejects(self):
        graph = copy.deepcopy(self.graph)
        graph["foundation"]["state"] = "REVOKED"
        self.assertEqual(evaluate_lowering(graph, "SYNTH-LOWERING-A")["verdict"], REJECT)

    def test_mixed_fault_precedence_order_independent(self):
        graph = copy.deepcopy(self.graph)
        graph["foundation"]["state"] = "REVOKED"
        graph["lowerings"][0]["evidence"] = [{"status": "NOT_EVALUATED"}, {"status": "FAIL"}]
        first = evaluate_lowering(graph, "SYNTH-LOWERING-A")
        graph["lowerings"][0]["evidence"].reverse()
        second = evaluate_lowering(graph, "SYNTH-LOWERING-A")
        self.assertEqual(first, second)
        self.assertEqual(first["verdict"], REJECT)
        self.assertIn("FOUNDATION_REVOKED", first["reason_codes"])
        self.assertIn("REQUIRED_CHECK_FAILED", first["reason_codes"])
        self.assertIn("REQUIRED_CHECK_NOT_EVALUATED", first["reason_codes"])
        self.assertEqual(first["primary_reason_code"], "FOUNDATION_REVOKED")

    def test_append_only_ledger_records_worker_and_machine_separately(self):
        with tempfile.TemporaryDirectory() as directory:
            database = str(Path(directory) / "wood.sqlite3")
            ledger = WoodLedger(database)
            ledger.record_worker_result("SYNTH-LOWERING-A", {"status": "SUCCEEDED", "verdict": "ACCEPT"})
            verdict = evaluate_lowering(self.graph, "SYNTH-LOWERING-A")
            ledger.record_machine_verdict(verdict)
            rows = ledger.events("SYNTH-LOWERING-A")
            self.assertEqual([x["event_type"] for x in rows],
                             ["UNTRUSTED_WORKER_RESULT", "CONDUCTOR_MACHINE_VERDICT"])
            self.assertEqual(rows[1]["payload"]["verdict"], ACCEPT)
            with sqlite3.connect(database) as raw:
                with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only ledger"):
                    raw.execute("DELETE FROM events")


if __name__ == "__main__":
    unittest.main(verbosity=2)
