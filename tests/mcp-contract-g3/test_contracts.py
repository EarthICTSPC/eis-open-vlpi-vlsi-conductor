#!/usr/bin/env python3
"""G3 schema + cross-record contract tests. No provider calls or external side effects."""
import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SIDECAR = json.loads((ROOT / "schema/task/eis-specialist-service-execution.schema.json").read_text())
MANIFEST = json.loads((ROOT / "schema/evidence/eis-artifact-manifest.schema.json").read_text())
FORMAT = FormatChecker()
DIGEST = "a" * 64
NOW = "2026-12-24T13:00:00Z"

TASK = {
    "task_id": "EIS-G3-TASK-001",
    "inputs": [{"uri": "input:source.bin", "media_type": "application/octet-stream", "sha256": DIGEST}],
}

def valid_records():
    binding = {
        "binding_id": "binding-001", "version": "0.2.0",
        "eis_task_id": TASK["task_id"], "eis_task_contract_ref": "https://example.invalid/eis-task-contract",
        "service_id": "synthetic-worker", "interface_type": "mcp_native",
        "service_task_id": "remote-task-001", "remote_status": "completed",
        "notification_mode": "polling", "current_attempt_id": "attempt-001",
        "artifact_manifest_ref": "manifest:manifest-001",
        "attempts": [{
            "attempt_id": "attempt-001", "service_task_id": "remote-task-001",
            "worker_id": "worker-001", "worker_version": "0.1.0", "status": "succeeded",
            "started_at": "2026-12-24T12:59:00Z", "finished_at": NOW
        }],
        "capabilities": {
            "tasks_extension": True, "polling": True, "notifications": False,
            "subscriptions": False, "cancellation": True, "durable_service_state": True,
            "restart_recovery": False, "produces_artifacts": True
        },
        "idempotency": {"key": "idem-001", "scope": "EIS-G3-TASK-001", "policy": "deduplicate"},
        "input_bindings": [{"artifact_id": "input:source.bin", "sha256": DIGEST}],
        "status_mapping": {
            "mapping_version": "eis-remote-status-map-0.1",
            "remote_status": "completed", "attempt_status": "succeeded",
            "mapping_rule_ref": "https://example.invalid/status-map"
        },
        "created_at": "2026-12-24T12:58:00Z", "events": []
    }
    manifest = {
        "manifest_id": "manifest-001", "version": "0.2.0", "created_at": NOW,
        "eis_task_id": TASK["task_id"], "service_task_id": "remote-task-001",
        "attempt_id": "attempt-001",
        "producer": {"service_id": "synthetic-worker"},
        "input_bindings": [{"artifact_id": "input:source.bin", "sha256": DIGEST}],
        "artifacts": [{
            "artifact_id": "output-001", "name": "result.json", "media_type": "application/json",
            "size_bytes": 2, "sha256": DIGEST, "uri": "artifact:result.json"
        }],
        "execution": {"attempt_id": "attempt-001", "worker_id": "worker-001", "worker_version": "0.1.0"}
    }
    return binding, manifest

def schema_errors(instance, schema):
    return list(Draft202012Validator(schema, format_checker=FORMAT).iter_errors(instance))

def semantic_errors(binding, manifest, task):
    errors = []
    mapping = binding.get("status_mapping", {})
    if mapping.get("remote_status") != binding.get("remote_status"):
        errors.append("status mapping does not preserve the observed remote status")
    expected = {
        "submitted": {"submitted"}, "acknowledged": {"submitted"}, "working": {"working"},
        "input_required": {"input_required"}, "completed": {"succeeded"}, "failed": {"failed"},
        "cancelled": {"cancelled"}, "expired": {"blocked", "inconclusive"}, "unknown": {"unknown", "inconclusive"}
    }
    if mapping.get("attempt_status") not in expected.get(binding.get("remote_status"), set()):
        errors.append("remote status has no permitted explicit EIS attempt-state mapping")
    attempts = binding.get("attempts", [])
    current = [a for a in attempts if a.get("attempt_id") == binding.get("current_attempt_id")]
    if len(current) != 1:
        errors.append("current_attempt_id must identify exactly one attempt")
    elif current[0].get("service_task_id") != binding.get("service_task_id"):
        errors.append("current attempt is not bound to the root service_task_id")
    elif current[0].get("status") != mapping.get("attempt_status"):
        errors.append("attempt status disagrees with the explicit status mapping")
    expected_inputs = sorted((x.get("uri"), x.get("sha256")) for x in task.get("inputs", []))
    actual_inputs = sorted((x.get("artifact_id"), x.get("sha256")) for x in binding.get("input_bindings", []))
    if expected_inputs != actual_inputs:
        errors.append("sidecar input_bindings do not exactly match canonical task inputs")
    produces = binding.get("capabilities", {}).get("produces_artifacts")
    if produces:
        if manifest is None:
            errors.append("artifact-producing service did not supply a manifest")
        else:
            if manifest.get("eis_task_id") != binding.get("eis_task_id"):
                errors.append("manifest EIS task identity mismatch")
            if manifest.get("service_task_id") != binding.get("service_task_id"):
                errors.append("manifest service task identity mismatch")
            if manifest.get("attempt_id") != binding.get("current_attempt_id"):
                errors.append("manifest attempt identity mismatch")
            m_inputs = sorted((x.get("artifact_id"), x.get("sha256")) for x in manifest.get("input_bindings", []))
            if m_inputs != expected_inputs:
                errors.append("manifest input_bindings do not exactly match canonical task inputs")
    elif manifest is not None or "artifact_manifest_ref" in binding:
        errors.append("non-artifact-producing service supplied an artifact manifest")
    return errors

class G3ContractTests(unittest.TestCase):
    def setUp(self):
        self.binding, self.manifest = valid_records()

    def assert_valid(self, binding=None, manifest=None, task=None):
        binding = binding or self.binding
        task = task or TASK
        self.assertEqual(schema_errors(binding, SIDECAR), [])
        if manifest is not None:
            self.assertEqual(schema_errors(manifest, MANIFEST), [])
        self.assertEqual(semantic_errors(binding, manifest, task), [])

    def test_00_positive_complete_task_attempt_artifact_binding(self):
        Draft202012Validator.check_schema(SIDECAR)
        Draft202012Validator.check_schema(MANIFEST)
        self.assert_valid(manifest=self.manifest)

    def test_01_reject_manifest_missing_attempt_binding(self):
        bad = copy.deepcopy(self.manifest); del bad["attempt_id"]
        self.assertTrue(schema_errors(bad, MANIFEST))

    def test_02_reject_producer_supplied_eis_acceptance(self):
        bad = copy.deepcopy(self.manifest); bad["eis_acceptance"] = "accepted"
        self.assertTrue(schema_errors(bad, MANIFEST))

    def test_02b_reject_producer_supplied_examiner_assessment(self):
        bad = copy.deepcopy(self.manifest); bad["examiner_assessment"] = "pass"
        self.assertTrue(schema_errors(bad, MANIFEST))

    def test_03_reject_missing_capability_declaration(self):
        bad = copy.deepcopy(self.binding); del bad["capabilities"]
        self.assertTrue(schema_errors(bad, SIDECAR))

    def test_04_reject_unmapped_or_mismatched_remote_status(self):
        bad = copy.deepcopy(self.binding); bad["status_mapping"]["remote_status"] = "failed"
        self.assertTrue(semantic_errors(bad, self.manifest, TASK))

    def test_05_reject_invalid_idempotency_behavior(self):
        bad = copy.deepcopy(self.binding); del bad["idempotency"]["policy"]
        self.assertTrue(schema_errors(bad, SIDECAR))

    def test_06_reject_missing_conditional_artifact_manifest(self):
        bad = copy.deepcopy(self.binding); del bad["artifact_manifest_ref"]
        self.assertTrue(schema_errors(bad, SIDECAR))

    def test_07_reject_missing_or_mismatched_input_binding(self):
        bad = copy.deepcopy(self.binding); bad["input_bindings"] = []
        self.assertTrue(semantic_errors(bad, self.manifest, TASK))

    def test_08_reject_manifest_attempt_mismatch(self):
        bad = copy.deepcopy(self.manifest); bad["attempt_id"] = "attempt-other"
        self.assertTrue(semantic_errors(self.binding, bad, TASK))

    def test_09_accept_no_artifact_no_input_task_without_manifest(self):
        binding = copy.deepcopy(self.binding)
        binding["capabilities"]["produces_artifacts"] = False
        binding["input_bindings"] = []
        task = {"task_id": TASK["task_id"], "inputs": []}
        binding.pop("artifact_manifest_ref", None)
        self.assert_valid(binding=binding, manifest=None, task=task)

    def test_10_reject_completed_mapped_to_failed(self):
        bad = copy.deepcopy(self.binding)
        bad["status_mapping"]["attempt_status"] = "failed"
        self.assertTrue(semantic_errors(bad, self.manifest, TASK))

    def test_11_reject_manifest_service_task_mismatch(self):
        bad = copy.deepcopy(self.manifest)
        bad["service_task_id"] = "different-remote-task"
        self.assertTrue(semantic_errors(self.binding, bad, TASK))

if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(G3ContractTests)
    )
    report = {
        "test": "EIS-MCP-INTEROPERABILITY-TEST-001 / G3",
        "status": "PASS" if result.wasSuccessful() else "FAIL",
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "python": __import__("sys").version,
        "schema_draft": "2020-12",
        "scope": "synthetic schema and cross-record contract validation only",
    }
    out = Path("g3-evidence"); out.mkdir(exist_ok=True)
    (out / "G3-RESULT.json").write_text(json.dumps(report, indent=2) + "\n")
    raise SystemExit(0 if result.wasSuccessful() else 1)
