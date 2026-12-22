"""Positive and adversarial tests for the public-only Wood reference loop."""
import copy, json, unittest
from pathlib import Path
from runtime import ACCEPT, INCONCLUSIVE, REJECT, dispatch_public_task, evaluate_all, evaluate_lowering
FIXTURE=Path(__file__).parent/"fixtures"/"shared-foundation-two-lowerings.json"
class WoodRuntimeTests(unittest.TestCase):
 def setUp(self): self.graph=json.loads(FIXTURE.read_text())
 def test_shared_foundation_independent_verdicts(self):
  r={x["lowering_id"]:x["verdict"] for x in evaluate_all(self.graph)}
  self.assertEqual(r["SYNTH-LOWERING-A"],ACCEPT); self.assertEqual(r["SYNTH-LOWERING-B"],INCONCLUSIVE)
 def test_worker_verdict_is_ignored(self):
  g=copy.deepcopy(self.graph); g["lowerings"][0]["worker_verdict"]="ACCEPT"
  self.assertEqual(evaluate_lowering(g,"SYNTH-LOWERING-B")["verdict"],INCONCLUSIVE)
 def test_private_rejected_before_dispatch(self):
  g=copy.deepcopy(self.graph); g["lift"]["classification"]="PRIVATE"; called=[]
  with self.assertRaisesRegex(ValueError,"PUBLIC_ONLY_POLICY_VIOLATION"): dispatch_public_task(g,lambda x:called.append(x))
  self.assertEqual(called,[])
 def test_unknown_artifact_classification_rejected_before_dispatch(self):
  g=copy.deepcopy(self.graph); g["lift"]["artifact_ref"]="SYNTH-OPAQUE"; called=[]
  with self.assertRaisesRegex(ValueError,"PUBLIC_ONLY_POLICY_VIOLATION"): dispatch_public_task(g,lambda x:called.append(x))
  self.assertEqual(called,[])
 def test_theorem_statement_drift_rejects(self):
  g=copy.deepcopy(self.graph); g["lift"]["obligations"][0]["statement_sha256"]="f"*64
  self.assertIn("THEOREM_STATEMENT_DIGEST_MISMATCH",evaluate_lowering(g,"SYNTH-LOWERING-A")["reason_codes"])
 def test_assumption_drift_rejects(self):
  g=copy.deepcopy(self.graph); g["lift"]["obligations"][0]["assumption_set_sha256"]="f"*64
  self.assertEqual(evaluate_lowering(g,"SYNTH-LOWERING-A")["verdict"],REJECT)
 def test_missing_applicability_is_inconclusive(self):
  g=copy.deepcopy(self.graph); del g["foundation"]["theorems"][0]["applicability"]
  r=evaluate_lowering(g,"SYNTH-LOWERING-A"); self.assertEqual(r["verdict"],INCONCLUSIVE)
 def test_wrong_embodiment_rejects(self):
  g=copy.deepcopy(self.graph); g["lowerings"][0]["embodiment_sha256"]="f"*64
  self.assertEqual(evaluate_lowering(g,"SYNTH-LOWERING-A")["verdict"],REJECT)
 def test_omitted_obligation_rejects(self):
  g=copy.deepcopy(self.graph); g["lowerings"][0]["mapped_obligation_ids"]=["OBL-ENERGY"]
  self.assertEqual(evaluate_lowering(g,"SYNTH-LOWERING-A")["verdict"],REJECT)
 def test_revoked_foundation_rejects(self):
  g=copy.deepcopy(self.graph); g["foundation"]["state"]="REVOKED"
  self.assertEqual(evaluate_lowering(g,"SYNTH-LOWERING-A")["verdict"],REJECT)
 def test_mixed_fault_precedence_order_independent(self):
  g=copy.deepcopy(self.graph); g["foundation"]["state"]="REVOKED"; g["lowerings"][0]["evidence"]=[{"status":"NOT_EVALUATED"},{"status":"FAIL"}]
  first=evaluate_lowering(g,"SYNTH-LOWERING-A")
  g["lowerings"][0]["evidence"].reverse()
  second=evaluate_lowering(g,"SYNTH-LOWERING-A")
  self.assertEqual(first,second)
  self.assertEqual(first["verdict"],REJECT)
if __name__=="__main__": unittest.main(verbosity=2)
