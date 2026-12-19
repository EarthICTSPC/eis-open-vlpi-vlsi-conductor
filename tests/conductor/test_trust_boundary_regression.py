import copy
import hashlib
import unittest
from scripts.conductor.trust_boundary_regression import evaluate_progress, evaluate_snapshot, validate_shape

def digest(label):
    return hashlib.sha256(label.encode("utf-8")).hexdigest()

def snapshot():
    return {"kind":"evidence_snapshot","task_id":"task-synthetic-001","attempt_id":"attempt-synthetic-001",
      "nonce_id":"nonce-synthetic-001","contract_digest":digest("contract"),"policy_digest":digest("policy"),
      "ledger_sequence":17,"inputs":[{"role":"SOURCE_A","digest":digest("source-a")},{"role":"CONFIG_B","digest":digest("config-b")}],
      "checks":[
        {"check_id":"custody","status":"PASS","evidence_digest":digest("custody"),"producer_class":"synthetic_trusted_adapter_fixture"},
        {"check_id":"proof_replay","status":"PASS","evidence_digest":digest("proof"),"producer_class":"synthetic_trusted_adapter_fixture"},
        {"check_id":"report_integrity","status":"PASS","evidence_digest":digest("report"),"producer_class":"synthetic_trusted_adapter_fixture"}]}

class TrustBoundaryRegressionTests(unittest.TestCase):
    REQUIRED = {"custody","proof_replay","report_integrity"}
    EXPECTED = [("SOURCE_A",digest("source-a")),("CONFIG_B",digest("config-b"))]
    IDENTITY = {"task_id":"task-synthetic-001","attempt_id":"attempt-synthetic-001","nonce_id":"nonce-synthetic-001","contract_digest":digest("contract")}

    def evaluate(self, data=None):
        return evaluate_snapshot(data or snapshot(),expected_identity=self.IDENTITY,expected_bindings=self.EXPECTED,required_checks=self.REQUIRED)

    def test_worker_result_schema_has_no_verdict(self):
        worker = {"kind":"worker_result","task_id":"t","attempt_id":"a","nonce_id":"n","contract_digest":digest("c"),
                  "candidate_artifacts":[digest("x")],"worker_claims":{"exit_code":0,"claimed_success":True}}
        self.assertEqual(validate_shape(worker),[])
        worker["verdict"] = "ACCEPT"
        self.assertTrue(validate_shape(worker))

    def test_worker_claims_are_not_evaluator_input(self):
        self.assertEqual(self.evaluate()["verdict"],"ACCEPT")

    def test_task_attempt_nonce_and_contract_are_bound(self):
        for field in ("task_id","attempt_id","nonce_id","contract_digest"):
            data=snapshot(); data[field]=digest("wrong") if field == "contract_digest" else "wrong"
            self.assertEqual(self.evaluate(data)["reason_codes"],["ATTEMPT_BINDING_MISMATCH"])

    def test_missing_or_unlisted_input_rejects(self):
        data=snapshot(); data["inputs"].pop()
        self.assertEqual(self.evaluate(data)["reason_codes"],["INPUT_BINDING_MISMATCH"])

    def test_exact_duplicate_input_rejects(self):
        data=snapshot(); data["inputs"].append(copy.deepcopy(data["inputs"][0]))
        self.assertEqual(self.evaluate(data)["reason_codes"],["DUPLICATE_INPUT_BINDING"])

    def test_conflicting_role_digest_rejects(self):
        data=snapshot(); data["inputs"][0]["digest"]=digest("tampered")
        self.assertEqual(self.evaluate(data)["verdict"],"REJECT")

    def test_failed_check_rejects(self):
        data=snapshot(); data["checks"][1]["status"]="FAIL"
        self.assertEqual(self.evaluate(data)["verdict"],"REJECT")

    def test_missing_or_unavailable_check_is_inconclusive(self):
        data=snapshot(); data["checks"][1]["status"]="UNAVAILABLE"
        self.assertEqual(self.evaluate(data)["verdict"],"INCONCLUSIVE")
        data=snapshot(); data["checks"].pop()
        self.assertEqual(self.evaluate(data)["verdict"],"INCONCLUSIVE")

    def test_duplicate_check_id_rejects(self):
        data=snapshot(); data["checks"].append(copy.deepcopy(data["checks"][0]))
        self.assertEqual(self.evaluate(data)["reason_codes"],["DUPLICATE_CHECK_RECORD"])

    def test_hotl_is_separate_and_scope_bound(self):
        hotl={"status":"APPROVED","scope":"release:synthetic","evidence_digest":digest("snapshot"),"expiry_sequence":20}
        self.assertFalse(evaluate_progress("REJECT",hotl,scope="release:synthetic",evidence_digest=digest("snapshot"),now_sequence=18))
        self.assertFalse(evaluate_progress("ACCEPT",hotl,scope="other",evidence_digest=digest("snapshot"),now_sequence=18))
        self.assertFalse(evaluate_progress("ACCEPT",hotl,scope="release:synthetic",evidence_digest=digest("other"),now_sequence=18))
        self.assertFalse(evaluate_progress("ACCEPT",hotl,scope="release:synthetic",evidence_digest=digest("snapshot"),now_sequence=21))
        self.assertTrue(evaluate_progress("ACCEPT",hotl,scope="release:synthetic",evidence_digest=digest("snapshot"),now_sequence=18))
        boolean_expiry = dict(hotl, expiry_sequence=True)
        self.assertFalse(evaluate_progress("ACCEPT",boolean_expiry,scope="release:synthetic",evidence_digest=digest("snapshot"),now_sequence=0))

    def test_unknown_fields_and_bad_digest_reject(self):
        data=snapshot(); data["extra"]=True
        self.assertTrue(validate_shape(data))
        data.pop("extra"); data["contract_digest"]="bad"
        self.assertTrue(validate_shape(data))

if __name__ == "__main__":
    unittest.main()
