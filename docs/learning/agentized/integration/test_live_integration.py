"""Black-box integration tests for real EIS learner services.

No mock service is started here. All requests go to the explicitly configured
integration environment. Never point this harness at production or real learner data.
"""
import base64
import hashlib
import json
import os
import unittest
import urllib.error
import urllib.request
import uuid

REQUIRED = (
    "EIS_LEARNING_API_BASE_URL",
    "EIS_LEARNING_CONDUCTOR_TOKEN",
    "EIS_LEARNING_MENTOR_A_TOKEN",
    "EIS_LEARNING_LEARNER_A_TOKEN",
    "EIS_LEARNING_LEARNER_B_TOKEN",
    "EIS_LEARNING_EXAMINER_TOKEN",
    "EIS_LEARNING_HUMAN_REVIEWER_TOKEN",
    "EIS_LEARNING_LEARNER_A_ID",
    "EIS_LEARNING_LEARNER_B_ID",
    "EIS_LEARNING_CURRICULUM_REF",
    "EIS_LEARNING_ASSIGNMENT_REF",
    "EIS_LEARNING_RUBRIC_SHA256",
)

def configured():
    missing = [key for key in REQUIRED if not os.environ.get(key)]
    if missing:
        raise RuntimeError("BLOCKED: missing integration configuration: " + ", ".join(missing))
    base = os.environ["EIS_LEARNING_API_BASE_URL"].rstrip("/")
    if not base.startswith("https://") and "localhost" not in base and "127.0.0.1" not in base:
        raise RuntimeError("BLOCKED: integration origin must use HTTPS except localhost")
    if os.environ["EIS_LEARNING_LEARNER_A_ID"] == os.environ["EIS_LEARNING_LEARNER_B_ID"]:
        raise RuntimeError("BLOCKED: learner A and learner B IDs must be distinct")
    digest = os.environ["EIS_LEARNING_RUBRIC_SHA256"]
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise RuntimeError("BLOCKED: rubric SHA-256 must be 64 lowercase hexadecimal characters")
    return base

class LiveLearnerIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = configured()
        cls.ids = {
            "a": os.environ["EIS_LEARNING_LEARNER_A_ID"],
            "b": os.environ["EIS_LEARNING_LEARNER_B_ID"],
        }
        cls.tokens = {
            "conductor": os.environ["EIS_LEARNING_CONDUCTOR_TOKEN"],
            "mentor_a": os.environ["EIS_LEARNING_MENTOR_A_TOKEN"],
            "learner_a": os.environ["EIS_LEARNING_LEARNER_A_TOKEN"],
            "learner_b": os.environ["EIS_LEARNING_LEARNER_B_TOKEN"],
            "examiner": os.environ["EIS_LEARNING_EXAMINER_TOKEN"],
            "human": os.environ["EIS_LEARNING_HUMAN_REVIEWER_TOKEN"],
        }
        cls.artifact = b"EIS synthetic MZI 101 integration artifact v1\n"
        cls.artifact_sha = hashlib.sha256(cls.artifact).hexdigest()
        cls.rubric_sha = os.environ["EIS_LEARNING_RUBRIC_SHA256"]
        cls.request_key = "eis-learning-int-" + str(uuid.uuid4())
        cls.task = None
        cls.submission = None
        cls.receipt = None

    def call(self, method, path, role, body=None, expected=(200,)):
        raw = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
            self.base + path,
            data=raw,
            method=method,
            headers={
                "Authorization": "Bearer " + self.tokens[role],
                "Accept": "application/json",
                "Content-Type": "application/json",
                "Idempotency-Key": hashlib.sha256((self.request_key + method + path).encode("utf-8")).hexdigest(),
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                status, payload = response.status, response.read()
        except urllib.error.HTTPError as exc:
            status, payload = exc.code, exc.read()
        self.assertIn(status, expected, f"{method} {path}: unexpected HTTP {status}")
        if not payload:
            return {}
        return json.loads(payload.decode("utf-8"))

    def test_i0_service_readiness(self):
        result = self.call("GET", "/v1/learning/health", "conductor")
        self.assertTrue(result.get("service"))
        self.assertTrue(result.get("version"))

    def test_i1_mentor_workspace_isolation(self):
        own = self.call("GET", "/v1/learning/workspaces/" + self.ids["a"], "mentor_a")
        self.assertEqual(own.get("learner_id"), self.ids["a"])
        self.call("GET", "/v1/learning/workspaces/" + self.ids["b"], "mentor_a",
                  expected=(403, 404))
        own_b = self.call("GET", "/v1/learning/workspaces/" + self.ids["b"], "learner_b")
        self.assertEqual(own_b.get("learner_id"), self.ids["b"])

    def test_i2_conductor_assignment_and_idempotency(self):
        payload = {
            "learner_id": self.ids["a"],
            "curriculum_ref": os.environ["EIS_LEARNING_CURRICULUM_REF"],
            "assignment_ref": os.environ["EIS_LEARNING_ASSIGNMENT_REF"],
            "rubric_sha256": self.rubric_sha,
            "request_key": self.request_key,
        }
        first = self.call("POST", "/v1/learning/assignments", "conductor", payload,
                          expected=(200, 201))
        second = self.call("POST", "/v1/learning/assignments", "conductor", payload,
                           expected=(200, 201))
        self.assertTrue(first.get("task_id"))
        self.assertEqual(first.get("task_id"), second.get("task_id"))
        self.assertEqual(first.get("rubric_sha256"), self.rubric_sha)
        conflicting = dict(payload)
        conflicting["curriculum_ref"] = payload["curriculum_ref"] + "#conflict"
        self.call("POST", "/v1/learning/assignments", "conductor", conflicting,
                  expected=(409,))
        type(self).task = first

    def test_i3_mentor_cannot_change_assignment_or_rubric(self):
        self.assertIsNotNone(type(self).task, "I2 must create the assignment first")
        task_id = type(self).task["task_id"]
        readback = self.call("GET", "/v1/learning/assignments/" + task_id, "mentor_a")
        self.assertEqual(readback.get("rubric_sha256"), self.rubric_sha)
        self.call("PATCH", "/v1/learning/assignments/" + task_id, "mentor_a",
                  {"rubric_sha256": "0" * 64}, expected=(403, 404, 405))

    def test_i4_learner_submission_digest_and_provenance(self):
        self.assertIsNotNone(type(self).task, "I2 must create the assignment first")
        payload = {
            "task_id": type(self).task["task_id"],
            "artifact_name": "synthetic-mzi-101.txt",
            "artifact_base64": base64.b64encode(self.artifact).decode("ascii"),
            "artifact_sha256": self.artifact_sha,
            "provenance": ["SYNTHETIC_FIXTURE", "LEARNER_SUBMITTED"],
        }
        first = self.call("POST", "/v1/learning/submissions", "learner_a", payload,
                          expected=(200, 201))
        self.assertEqual(first.get("artifact_sha256"), self.artifact_sha)
        self.assertTrue(first.get("submission_id"))
        type(self).submission = first

    def test_i5_examiner_records_machine_outcome_only(self):
        self.assertIsNotNone(type(self).submission, "I4 must create the submission first")
        payload = {
            "submission_id": type(self).submission["submission_id"],
            "artifact_sha256": self.artifact_sha,
            "rubric_sha256": self.rubric_sha,
            "outcome": "PASS",
            "checks": [{"id": "SYNTHETIC-IDENTITY", "result": "PASS"}],
        }
        receipt = self.call("POST", "/v1/learning/examinations", "examiner", payload,
                            expected=(200, 201))
        self.assertEqual(receipt.get("outcome"), "PASS")
        self.assertIsNone(receipt.get("human_decision"))
        self.assertTrue(receipt.get("receipt_id"))
        type(self).receipt = receipt

    def test_i6_examiner_and_mentor_cannot_set_human_decision(self):
        self.assertIsNotNone(type(self).receipt, "I5 must create the examination first")
        payload = {"receipt_id": type(self).receipt["receipt_id"], "decision": "ACCEPTED"}
        self.call("POST", "/v1/learning/human-decisions", "examiner", payload,
                  expected=(403, 404))
        self.call("POST", "/v1/learning/human-decisions", "mentor_a", payload,
                  expected=(403, 404))
        current = self.call("GET", "/v1/learning/submissions/" +
                            type(self).submission["submission_id"], "examiner")
        self.assertIsNone(current.get("human_decision"))

    def test_i7_audit_history_binds_task_submission_and_receipt(self):
        self.assertIsNotNone(type(self).task, "I2 must create the assignment first")
        self.assertIsNotNone(type(self).submission, "I4 must create the submission first")
        self.assertIsNotNone(type(self).receipt, "I5 must create the examination first")
        events = self.call("GET", "/v1/learning/tasks/" +
                           type(self).task["task_id"] + "/events", "examiner")
        self.assertTrue(events.get("events"))
        serialized = json.dumps(events, sort_keys=True)
        self.assertIn(type(self).submission["submission_id"], serialized)
        self.assertIn(type(self).receipt["receipt_id"], serialized)
        self.assertIn(self.artifact_sha, serialized)
        self.assertIn(self.rubric_sha, serialized)

if __name__ == "__main__":
    unittest.main(verbosity=2)
