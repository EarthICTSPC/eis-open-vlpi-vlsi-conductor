"""Idempotency, lifecycle recovery and deterministic replay tests."""
import copy,json,tempfile,unittest
from pathlib import Path
from ledger import WoodLedger
from orchestrator import intake_and_evaluate,replay_task
from runtime import ACCEPT,INCONCLUSIVE
FIXTURE=Path(__file__).parent/"fixtures"/"shared-foundation-two-lowerings.json"
class WoodRecoveryReplayTests(unittest.TestCase):
    def setUp(self): self.graph=json.loads(FIXTURE.read_text())
    def ledger(self,d): return WoodLedger(str(Path(d)/"wood.sqlite3"))
    def test_same_task_same_snapshot_is_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            l=self.ledger(d); calls=[]
            a=intake_and_evaluate("IDEMP-1",self.graph,l,lambda g:calls.append(g) or {"ok":True})
            count=len(l.task_events("IDEMP-1"))
            b=intake_and_evaluate("IDEMP-1",self.graph,l,lambda g:calls.append(g) or {"ok":True})
            self.assertEqual(len(calls),1); self.assertEqual(len(l.task_events("IDEMP-1")),count+1)
            self.assertEqual([x["verdict_id"] for x in a["verdicts"]],[x["verdict_id"] for x in b["verdicts"]])
    def test_task_id_reuse_with_different_snapshot_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            l=self.ledger(d); intake_and_evaluate("REUSE-1",self.graph,l)
            changed=copy.deepcopy(self.graph); changed["lift"]["application_domain"]="different-domain"
            with self.assertRaisesRegex(ValueError,"TASK_ID_REUSE_WITH_DIFFERENT_SNAPSHOT"):
                intake_and_evaluate("REUSE-1",changed,l)
            self.assertEqual(len([e for e in l.task_events("REUSE-1") if e["event_type"]=="TASK_SNAPSHOT_ACCEPTED"]),1)
    def test_crash_after_snapshot_recovers_without_worker(self):
        with tempfile.TemporaryDirectory() as d:
            l=self.ledger(d)
            def crash(s):
                if s=="AFTER_SNAPSHOT": raise RuntimeError("injected crash")
            with self.assertRaisesRegex(RuntimeError,"injected crash"):
                intake_and_evaluate("CRASH-1",self.graph,l,lambda g:self.fail("worker ran"),crash)
            result=intake_and_evaluate("CRASH-1",self.graph,l)
            self.assertEqual([x["verdict"] for x in result["verdicts"]],[ACCEPT,INCONCLUSIVE])
            self.assertTrue(any(e["event_type"]=="TASK_COMPLETED" for e in l.task_events("CRASH-1")))
    def test_crash_after_first_verdict_adds_only_missing_verdict(self):
        with tempfile.TemporaryDirectory() as d:
            l=self.ledger(d)
            def crash(s):
                if s=="AFTER_VERDICT:SYNTH-LOWERING-A": raise RuntimeError("injected crash")
            with self.assertRaisesRegex(RuntimeError,"injected crash"):
                intake_and_evaluate("CRASH-2",self.graph,l,crash_hook=crash)
            self.assertEqual(len([e for e in l.task_events("CRASH-2") if e["event_type"]=="CONDUCTOR_MACHINE_VERDICT"]),1)
            result=replay_task("CRASH-2",l)
            self.assertEqual(len([e for e in l.task_events("CRASH-2") if e["event_type"]=="CONDUCTOR_MACHINE_VERDICT"]),2)
            self.assertEqual([x["verdict"] for x in result["verdicts"]],[ACCEPT,INCONCLUSIVE])
    def test_replay_ignores_worker_claims_and_is_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            l=self.ledger(d)
            first=intake_and_evaluate("REPLAY-1",self.graph,l,lambda g:{"verdict":"ACCEPT","reason_codes":["FORGED"]})
            replay=replay_task("REPLAY-1",l)
            self.assertEqual([x["verdict_id"] for x in first["verdicts"]],[x["verdict_id"] for x in replay["verdicts"]])
            self.assertEqual(replay["verdicts"][1]["verdict"],INCONCLUSIVE)
            self.assertTrue(l.verify_chain()["valid"])
    def test_crash_after_worker_does_not_dispatch_twice(self):
        with tempfile.TemporaryDirectory() as d:
            l=self.ledger(d); calls=[]
            def crash(s):
                if s=="AFTER_WORKER_RESULT": raise RuntimeError("injected crash")
            with self.assertRaisesRegex(RuntimeError,"injected crash"):
                intake_and_evaluate("CRASH-3",self.graph,l,lambda g:calls.append(g) or {"ok":True},crash)
            result=intake_and_evaluate("CRASH-3",self.graph,l,lambda g:calls.append(g) or {"ok":True})
            self.assertEqual(len(calls),1); self.assertTrue(result["ledger_integrity"]["valid"])
if __name__=="__main__": unittest.main(verbosity=2)
