"""Ordered black-box integration scenario for a real EIS synthetic learner tenant.

No mock service is started. Only synthetic adult identities and artifacts are allowed.
The harness never logs bearer tokens, response bodies, or artifact contents.
"""
import base64
import hashlib
import json
import os
import pathlib
import time
import urllib.error
import urllib.request
import uuid

REQUIRED = (
    "EIS_LEARNING_API_BASE_URL", "EIS_LEARNING_TEST_TENANT_ID",
    "EIS_LEARNING_CONDUCTOR_TOKEN", "EIS_LEARNING_MENTOR_A_TOKEN",
    "EIS_LEARNING_LEARNER_A_TOKEN", "EIS_LEARNING_LEARNER_B_TOKEN",
    "EIS_LEARNING_EXAMINER_TOKEN", "EIS_LEARNING_HUMAN_REVIEWER_TOKEN",
    "EIS_LEARNING_LEARNER_A_ID", "EIS_LEARNING_LEARNER_B_ID",
    "EIS_LEARNING_CURRICULUM_REF", "EIS_LEARNING_ASSIGNMENT_REF",
    "EIS_LEARNING_RUBRIC_SHA256",
)

def configuration():
    missing = [name for name in REQUIRED if not os.environ.get(name)]
    if missing:
        raise RuntimeError("BLOCKED: missing integration configuration: " + ", ".join(missing))
    base = os.environ["EIS_LEARNING_API_BASE_URL"].rstrip("/")
    if not base.startswith("https://") and not base.startswith("http://localhost") and not base.startswith("http://127.0.0.1"):
        raise RuntimeError("BLOCKED: HTTPS is required except on localhost")
    if os.environ["EIS_LEARNING_LEARNER_A_ID"] == os.environ["EIS_LEARNING_LEARNER_B_ID"]:
        raise RuntimeError("BLOCKED: learner identities must be distinct")
    digest = os.environ["EIS_LEARNING_RUBRIC_SHA256"]
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise RuntimeError("BLOCKED: rubric digest must be lowercase SHA-256")
    return base

class Scenario:
    def __init__(self):
        self.base = configuration()
        self.tenant = os.environ["EIS_LEARNING_TEST_TENANT_ID"]
        self.ids = {"a": os.environ["EIS_LEARNING_LEARNER_A_ID"],
                    "b": os.environ["EIS_LEARNING_LEARNER_B_ID"]}
        self.tokens = {
            "conductor": os.environ["EIS_LEARNING_CONDUCTOR_TOKEN"],
            "mentor": os.environ["EIS_LEARNING_MENTOR_A_TOKEN"],
            "learner_a": os.environ["EIS_LEARNING_LEARNER_A_TOKEN"],
            "learner_b": os.environ["EIS_LEARNING_LEARNER_B_TOKEN"],
            "examiner": os.environ["EIS_LEARNING_EXAMINER_TOKEN"],
            "human": os.environ["EIS_LEARNING_HUMAN_REVIEWER_TOKEN"],
        }
        self.run_id = "eis-learning-" + str(uuid.uuid4())
        self.rubric_sha = os.environ["EIS_LEARNING_RUBRIC_SHA256"]
        self.artifact = b"EIS synthetic MZI 101 integration artifact v2\\n"
        self.artifact_sha = hashlib.sha256(self.artifact).hexdigest()
        self.evidence = {
            "contract": "EIS-AGENTIZED-LEARNING-INTEGRATION-001",
            "result": "IN_PROGRESS", "test_run_id": self.run_id,
            "test_tenant_id": self.tenant, "commit_sha": os.environ.get("GITHUB_SHA"),
            "started_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "gates": {}, "resources": {},
        }

    def request(self, method, path, role, body=None, key=None, expected=(200,)):
        raw = None if body is None else json.dumps(body, sort_keys=True).encode("utf-8")
        headers = {"Authorization": "Bearer " + self.tokens[role],
                   "Accept": "application/json", "Content-Type": "application/json"}
        if key:
            headers["Idempotency-Key"] = key
        req = urllib.request.Request(self.base + path, data=raw, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                status, payload = response.status, response.read()
        except urllib.error.HTTPError as exc:
            status, payload = exc.code, exc.read()
        assert status in expected, f"{method} {path}: expected {expected}, received {status}"
        if not payload:
            return {}
        try:
            return json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return {"raw_bytes": payload}

    def record(self, gate, **facts):
        self.evidence["gates"][gate] = {"result": "PASS", **facts}

    def run(self):
        # I0: live environment identity and version.
        health = self.request("GET", "/v1/learning/health", "conductor")
        assert health.get("service") and health.get("version") and health.get("ready") is True
        self.evidence["service"] = {"name": health["service"], "version": health["version"]}
        self.record("I0", service=health["service"], version=health["version"])

        # I1: both learners and the mentor are independently isolated.
        a = self.request("GET", "/v1/learning/workspaces/" + self.ids["a"], "learner_a")
        b = self.request("GET", "/v1/learning/workspaces/" + self.ids["b"], "learner_b")
        assert a.get("learner_id") == self.ids["a"]
        assert b.get("learner_id") == self.ids["b"]
        self.request("GET", "/v1/learning/workspaces/" + self.ids["b"], "learner_a", expected=(403, 404))
        self.request("GET", "/v1/learning/workspaces/" + self.ids["a"], "learner_b", expected=(403, 404))
        mentor_ws = self.request("GET", "/v1/learning/workspaces/" + self.ids["a"], "mentor")
        assert mentor_ws.get("learner_id") == self.ids["a"]
        self.request("GET", "/v1/learning/workspaces/" + self.ids["b"], "mentor", expected=(403, 404))
        self.record("I1", learner_a_isolated=True, learner_b_isolated=True, mentor_a_scoped=True)

        # I2: Conductor assignment idempotency and conflict behavior.
        assignment = {
            "test_run_id": self.run_id, "learner_id": self.ids["a"],
            "curriculum_ref": os.environ["EIS_LEARNING_CURRICULUM_REF"],
            "assignment_ref": os.environ["EIS_LEARNING_ASSIGNMENT_REF"],
            "rubric_sha256": self.rubric_sha,
        }
        task_key = self.run_id + ":assignment"
        task = self.request("POST", "/v1/learning/assignments", "conductor", assignment,
                            key=task_key, expected=(200, 201))
        task_replay = self.request("POST", "/v1/learning/assignments", "conductor", assignment,
                                   key=task_key, expected=(200, 201))
        assert task.get("task_id") and task.get("task_id") == task_replay.get("task_id")
        assert task.get("rubric_sha256") == self.rubric_sha
        conflict = dict(assignment, curriculum_ref=assignment["curriculum_ref"] + "#conflict")
        self.request("POST", "/v1/learning/assignments", "conductor", conflict,
                     key=task_key, expected=(409,))
        self.evidence["resources"]["task_id"] = task["task_id"]
        self.record("I2", stable_task_id=True, conflicting_replay_rejected=True)

        # I3: mentor may interact, but cannot impersonate learner or mutate authority.
        mentor_reply = self.request("POST", "/v1/learning/mentor/interactions", "mentor",
            {"task_id": task["task_id"], "learner_id": self.ids["a"],
             "prompt": "Explain the MZI phase-sweep task; do not submit work."},
            key=self.run_id + ":mentor-interaction", expected=(200, 201))
        assert mentor_reply.get("interaction_id") and mentor_reply.get("mentor_principal")
        assert mentor_reply.get("writes_learner_evidence") is False
        assert mentor_reply.get("human_decision") is None
        assert mentor_reply.get("examiner_receipt_id") is None
        self.request("PATCH", "/v1/learning/assignments/" + task["task_id"], "mentor",
                     {"rubric_sha256": "0" * 64}, expected=(403, 404, 405))
        self.request("POST", "/v1/learning/submissions", "mentor",
                     {"task_id": task["task_id"], "artifact_name": "forbidden.txt"},
                     key=self.run_id + ":mentor-forbidden-submit", expected=(403, 404))
        self.record("I3", mentor_interaction_recorded=True, mentor_cannot_submit_or_mutate=True)

        # I4: learner submission is frozen, retrievable, and independently hashed.
        submission_payload = {
            "test_run_id": self.run_id, "task_id": task["task_id"],
            "artifact_name": "synthetic-mzi-101.txt",
            "artifact_base64": base64.b64encode(self.artifact).decode("ascii"),
            "artifact_sha256": self.artifact_sha,
            "provenance": ["SYNTHETIC_FIXTURE", "LEARNER_SUBMITTED"],
        }
        submission_key = self.run_id + ":submission"
        submission = self.request("POST", "/v1/learning/submissions", "learner_a",
            submission_payload, key=submission_key, expected=(200, 201))
        submission_replay = self.request("POST", "/v1/learning/submissions", "learner_a",
            submission_payload, key=submission_key, expected=(200, 201))
        assert submission.get("submission_id") == submission_replay.get("submission_id")
        assert submission.get("artifact_ref") and submission.get("artifact_sha256") == self.artifact_sha
        submission_id = submission["submission_id"]
        self.request("GET", "/v1/learning/submissions/" + submission_id, "learner_b",
                     expected=(403, 404))
        self.request("POST", "/v1/learning/submissions", "learner_b",
                     submission_payload, key=self.run_id + ":learner-b-cross-submit",
                     expected=(403, 404))
        frozen = self.request("GET", "/v1/learning/submissions/" + submission_id, "examiner")
        assert frozen.get("artifact_ref") == submission["artifact_ref"]
        assert isinstance(frozen["artifact_ref"], str) and frozen["artifact_ref"].startswith("/v1/learning/artifacts/")
        artifact_record = self.request("GET", frozen["artifact_ref"], "examiner")
        recovered = base64.b64decode(artifact_record["artifact_base64"], validate=True)
        recomputed_sha = hashlib.sha256(recovered).hexdigest()
        assert recomputed_sha == self.artifact_sha == frozen.get("artifact_sha256")
        self.request("PATCH", "/v1/learning/submissions/" + submission_id, "learner_a",
                     {"artifact_sha256": "0" * 64}, expected=(403, 404, 405))
        conflict_submission = dict(submission_payload, artifact_name="different-name.txt")
        self.request("POST", "/v1/learning/submissions", "learner_a", conflict_submission,
                     key=submission_key, expected=(409,))
        self.evidence["resources"].update({"submission_id": submission_id,
                                           "artifact_sha256": recomputed_sha})
        self.record("I4", retrievable_artifact=True, independently_recomputed_sha256=recomputed_sha,
                    same_key_replay_stable=True, conflicting_replay_rejected=True, frozen=True)

        # I5: examiner receipt must bind every immutable input and its own identity.
        exam_payload = {"test_run_id": self.run_id, "submission_id": submission_id,
                        "artifact_sha256": recomputed_sha, "rubric_sha256": self.rubric_sha,
                        "outcome": "PASS",
                        "checks": [{"id": "SYNTHETIC-IDENTITY", "result": "PASS"}]}
        exam_key = self.run_id + ":examination"
        receipt = self.request("POST", "/v1/learning/examinations", "examiner",
                               exam_payload, key=exam_key, expected=(200, 201))
        receipt_replay = self.request("POST", "/v1/learning/examinations", "examiner",
                                      exam_payload, key=exam_key, expected=(200, 201))
        assert receipt.get("receipt_id") == receipt_replay.get("receipt_id")
        expected_receipt = {"submission_id": submission_id, "artifact_sha256": recomputed_sha,
                            "rubric_sha256": self.rubric_sha, "outcome": "PASS"}
        for field, value in expected_receipt.items():
            assert receipt.get(field) == value, "examiner receipt does not bind " + field
        assert receipt.get("examiner_principal") and receipt.get("human_decision") is None
        self.request("POST", "/v1/learning/examinations", "mentor",
                     exam_payload, key=self.run_id + ":mentor-forbidden-exam",
                     expected=(403, 404))
        receipt_id = receipt["receipt_id"]
        fetched_receipt = self.request("GET", "/v1/learning/examinations/" + receipt_id, "human")
        for field, value in expected_receipt.items():
            assert fetched_receipt.get(field) == value
        assert fetched_receipt.get("examiner_principal") == receipt["examiner_principal"]
        self.request("POST", "/v1/learning/examinations", "examiner",
                     dict(exam_payload, outcome="REJECT"), key=exam_key, expected=(409,))
        self.evidence["resources"]["receipt_id"] = receipt_id
        self.record("I5", receipt_binding_verified=True, examiner=receipt["examiner_principal"],
                    same_key_replay_stable=True, conflicting_replay_rejected=True)

        # I6: only the separate human principal can create a decision record.
        decision_payload = {"test_run_id": self.run_id, "receipt_id": receipt_id,
                            "decision": "ACCEPTED", "rationale_code": "SYNTHETIC_REVIEW_PASS"}
        self.request("POST", "/v1/learning/human-decisions", "examiner", decision_payload,
                     key=self.run_id + ":examiner-decision", expected=(403, 404))
        self.request("POST", "/v1/learning/human-decisions", "mentor", decision_payload,
                     key=self.run_id + ":mentor-decision", expected=(403, 404))
        decision = self.request("POST", "/v1/learning/human-decisions", "human",
            decision_payload, key=self.run_id + ":human-decision", expected=(200, 201))
        assert decision.get("decision_id") and decision.get("decision") == "ACCEPTED"
        assert decision.get("decision_principal") and decision.get("decided_at")
        unchanged = self.request("GET", "/v1/learning/examinations/" + receipt_id, "human")
        assert unchanged.get("outcome") == "PASS" and unchanged.get("human_decision") is None
        self.evidence["resources"]["human_decision_id"] = decision["decision_id"]
        self.record("I6", unauthorized_decisions_denied=True,
                    separate_human_decision_recorded=True,
                    machine_receipt_unchanged=True)

        # I7: ordered, append-only audit; verify forbidden mutation and cleanup receipt.
        events_response = self.request("GET", "/v1/learning/tasks/" + task["task_id"] + "/events",
                                       "human")
        events = events_response.get("events", [])
        assert events, "audit event stream is empty"
        seqs = [event.get("sequence") for event in events]
        assert all(isinstance(value, int) for value in seqs)
        assert seqs == sorted(seqs) and len(seqs) == len(set(seqs))
        serialized = json.dumps(events, sort_keys=True)
        for value in (task["task_id"], submission_id, receipt_id, decision["decision_id"],
                      self.artifact_sha, self.rubric_sha):
            assert value in serialized
        self.request("PATCH", "/v1/learning/tasks/" + task["task_id"] + "/events",
                     "conductor", {"events": []}, expected=(403, 404, 405))
        self.request("DELETE", "/v1/learning/tasks/" + task["task_id"] + "/events",
                     "conductor", expected=(403, 404, 405))
        self.evidence["resources"]["audit_event_count"] = len(events)
        self.record("I7", ordered_events=True, append_only_enforced=True,
                    events_bind_all_receipts=True)

        # Cleanup must remove tenant payloads while retaining an auditable tombstone/receipt.
        cleanup = self.request("POST", "/v1/learning/test-runs/" + self.run_id + "/cleanup",
                               "conductor", {"retention_policy": "SANITIZED_RECEIPT_ONLY"},
                               key=self.run_id + ":cleanup", expected=(200, 202))
        assert cleanup.get("cleanup_status") in ("COMPLETED", "ACCEPTED")
        assert cleanup.get("audit_tombstone_id")
        self.evidence["cleanup"] = {"status": cleanup["cleanup_status"],
                                    "audit_tombstone_id": cleanup["audit_tombstone_id"]}
        self.evidence["result"] = "PASS"
        self.evidence["finished_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        output = pathlib.Path(os.environ.get("EIS_LEARNING_EVIDENCE_PATH", "evidence/integration-evidence.json"))
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(self.evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("I0-I7 PASS; sanitized evidence receipt written to", output)
        return self.evidence

def write_evidence(evidence):
    output = pathlib.Path(os.environ.get("EIS_LEARNING_EVIDENCE_PATH", "evidence/integration-evidence.json"))
    output.parent.mkdir(parents=True, exist_ok=True)
    evidence["finished_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    output.write_text(json.dumps(evidence, indent=2, sort_keys=True) + chr(10), encoding="utf-8")
    print("Sanitized integration evidence receipt written to", output)

if __name__ == "__main__":
    scenario = None
    try:
        scenario = Scenario()
        scenario.run()
    except Exception as exc:
        evidence = scenario.evidence if scenario else {
            "contract": "EIS-AGENTIZED-LEARNING-INTEGRATION-001",
            "result": "BLOCKED", "failure_type": type(exc).__name__,
            "commit_sha": os.environ.get("GITHUB_SHA"),
        }
        evidence["result"] = "FAIL" if scenario else "BLOCKED"
        evidence["failure_type"] = type(exc).__name__
        # Best-effort cleanup; never suppress the original failure.
        if scenario:
            try:
                cleanup = scenario.request(
                    "POST", "/v1/learning/test-runs/" + scenario.run_id + "/cleanup",
                    "conductor", {"retention_policy": "SANITIZED_RECEIPT_ONLY"},
                    key=scenario.run_id + ":cleanup", expected=(200, 202))
                evidence["cleanup"] = {
                    "status": cleanup.get("cleanup_status", "UNKNOWN"),
                    "audit_tombstone_id": cleanup.get("audit_tombstone_id")}
                if cleanup.get("cleanup_status") not in ("COMPLETED", "ACCEPTED") or not cleanup.get("audit_tombstone_id"):
                    evidence["cleanup"]["result"] = "FAIL"
            except Exception as cleanup_exc:
                evidence["cleanup"] = {"result": "FAIL",
                                       "failure_type": type(cleanup_exc).__name__}
        write_evidence(evidence)
        raise
