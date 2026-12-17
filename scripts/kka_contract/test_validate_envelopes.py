import hashlib
import tempfile
import unittest
from pathlib import Path

from scripts.kka_contract.validate_envelopes import EnvelopeError, validate_pair


COMMIT = "ed9498a9de21d80cde744b9ab5d3986e1a3bac83"


def make_task():
    return {
        "schema_version": "1.0.0",
        "task_id": "task-synthetic-001",
        "contract_id": "EIS-KKA-VRT-OPERATOR-CONTRACT-001",
        "contract_version": "0.1",
        "workload": {
            "workload_id": "EIS-VIDEO-VSR4-REDS4-001",
            "vrt_commit": COMMIT,
            "module_path": "model.stage1.residual_group1.blocks[0].attn",
            "frame_window": 6,
            "spatial_crop": "64x64",
            "channels": 120,
            "heads": 6
        },
        "requested_scope": "g1_trace",
        "source": {
            "repository": "https://github.com/JingyunLiang/VRT",
            "commit": COMMIT,
            "config_digest": None
        },
        "artifacts": [
            {"artifact_id": "reds4-input", "role": "reds4_input", "custody_state": "PENDING"},
            {"artifact_id": "vrt-checkpoint", "role": "vrt_checkpoint", "custody_state": "PENDING"},
            {"artifact_id": "spynet-checkpoint", "role": "spynet_checkpoint", "custody_state": "PENDING"}
        ],
        "authorization": {
            "runtime_execution_authorized": False,
            "runtime_authorization_evidence_ref": None,
            "rights": [
                {"asset": "vrt_source", "status": "PENDING", "evidence_ref": None},
                {"asset": "vrt_checkpoint", "status": "PENDING", "evidence_ref": None},
                {"asset": "spynet_checkpoint", "status": "PENDING", "evidence_ref": None},
                {"asset": "reds4_dataset", "status": "PENDING", "evidence_ref": None}
            ],
            "paid_compute_authorized": False,
            "simulation_authorized": False
        },
        "policy": {
            "forbid_electronic_softmax_in_kka_path": True,
            "forbid_hardware_selection": True,
            "preserve_track_a_pr_115": True,
            "preserve_issue_117": True
        },
        "requested_evidence": ["source_trace", "tensor_artifacts"]
    }


def make_result():
    unknown = {"value": None, "unit": "not_applicable", "epistemic_tag": "UNKNOWN", "evidence_ref": None}
    reasons = [
        "INPUT_CUSTODY_INCOMPLETE:reds4-input,spynet-checkpoint,vrt-checkpoint",
        "REFERENCE_EXECUTION_NOT_COMPLETED",
        "RIGHTS_NOT_CLEARED:reds4_dataset,spynet_checkpoint,vrt_checkpoint,vrt_source",
        "RUNTIME_NOT_AUTHORIZED",
        "VERIFIED_G1_TRACE_MISSING"
    ]
    return {
        "schema_version": "1.0.0",
        "task_id": "task-synthetic-001",
        "attempt_id": "attempt-synthetic-001",
        "execution": {
            "status": "NOT_RUN",
            "started_at": None,
            "completed_at": None,
            "runtime_authorized": False,
            "source_commit": None,
            "config_digest": None,
            "environment_ref": None,
            "command_ref": None
        },
        "gate": {"disposition": "INCONCLUSIVE", "scope": "g1_trace", "reason_codes": reasons},
        "artifacts": [],
        "operator_path": {
            "softmax_policy": {
                "forbidden_in_kka_path": True,
                "observed_in_kka_path": None,
                "audit_evidence_ref": None
            },
            "operations": []
        },
        "metrics": {
            "PSNR": dict(unknown), "SSIM": dict(unknown), "LPIPS": dict(unknown),
            "latency": dict(unknown), "energy": dict(unknown), "operational_co2e": dict(unknown)
        },
        "assumptions": [],
        "uncertainties": [{"statement": "No runtime evidence exists in this synthetic fixture.", "epistemic_tag": "UNKNOWN", "evidence_ref": None}],
        "unresolved_obligations": ["Resolve rights and acquire authorized, hash-verified artifacts."]
    }


class EnvelopeGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.artifact_root = Path(self.temp.name)
        self.task = make_task()
        self.result = make_result()

    def tearDown(self):
        self.temp.cleanup()

    def test_committed_pending_examples_validate(self):
        repo_root = Path(__file__).resolve().parents[2]
        task = __import__("json").loads((repo_root / "examples/kka/task.pending.example.json").read_text())
        result = __import__("json").loads((repo_root / "examples/kka/result.pending.example.json").read_text())
        disposition, _ = validate_pair(task, result, self.artifact_root)
        self.assertEqual(disposition, "INCONCLUSIVE")

    def test_pending_no_run_is_inconclusive_not_rejected(self):
        disposition, reasons = validate_pair(self.task, self.result, self.artifact_root)
        self.assertEqual(disposition, "INCONCLUSIVE")
        self.assertIn("REFERENCE_EXECUTION_NOT_COMPLETED", reasons)

    def test_authorized_but_unstarted_task_remains_inconclusive(self):
        self.task["authorization"]["runtime_execution_authorized"] = True
        self.result["execution"]["runtime_authorized"] = True
        self.result["gate"]["reason_codes"] = [
            "INPUT_CUSTODY_INCOMPLETE:reds4-input,spynet-checkpoint,vrt-checkpoint",
            "REFERENCE_EXECUTION_NOT_COMPLETED",
            "RIGHTS_NOT_CLEARED:reds4_dataset,spynet_checkpoint,vrt_checkpoint,vrt_source",
            "RUNTIME_AUTHORIZATION_EVIDENCE_PENDING",
            "VERIFIED_G1_TRACE_MISSING"
        ]
        disposition, _ = validate_pair(self.task, self.result, self.artifact_root)
        self.assertEqual(disposition, "INCONCLUSIVE")

    def test_task_result_identity_mismatch_fails_closed(self):
        self.result["task_id"] = "different-task"
        with self.assertRaisesRegex(EnvelopeError, "do not match"):
            validate_pair(self.task, self.result, self.artifact_root)

    def test_unauthorized_execution_attempt_is_rejected(self):
        self.result["execution"]["status"] = "COMPLETED"
        self.result["gate"]["disposition"] = "REJECT"
        self.result["gate"]["reason_codes"] = ["UNAUTHORIZED_EXECUTION_ATTEMPT"]
        disposition, _ = validate_pair(self.task, self.result, self.artifact_root)
        self.assertEqual(disposition, "REJECT")

    def test_electronic_softmax_in_kka_path_is_rejected(self):
        self.result["operator_path"]["softmax_policy"]["observed_in_kka_path"] = True
        self.result["gate"]["disposition"] = "REJECT"
        self.result["gate"]["reason_codes"] = ["ELECTRONIC_SOFTMAX_OBSERVED_IN_KKA_PATH"]
        disposition, _ = validate_pair(self.task, self.result, self.artifact_root)
        self.assertEqual(disposition, "REJECT")

    def test_measured_metric_without_verified_artifact_is_rejected(self):
        self.result["metrics"]["PSNR"] = {
            "value": 31.2, "unit": "dB", "epistemic_tag": "MEASURED", "evidence_ref": None
        }
        self.result["gate"]["disposition"] = "REJECT"
        self.result["gate"]["reason_codes"] = ["MEASURED_WITHOUT_VERIFIED_ARTIFACT:PSNR"]
        disposition, _ = validate_pair(self.task, self.result, self.artifact_root)
        self.assertEqual(disposition, "REJECT")

    def test_verified_input_hash_is_checked_against_bytes(self):
        artifact = self.artifact_root / "fixture.bin"
        artifact.write_bytes(b"synthetic fixture")
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        self.task["artifacts"] = [{
            "artifact_id": "synthetic-input", "role": "reds4_input",
            "custody_state": "VERIFIED", "sha256": digest, "path": "fixture.bin"
        }]
        self.result["gate"]["reason_codes"] = [
            "REFERENCE_EXECUTION_NOT_COMPLETED",
            "RUNTIME_NOT_AUTHORIZED",
            "RIGHTS_NOT_CLEARED:reds4_dataset,spynet_checkpoint,vrt_checkpoint,vrt_source",
            "VERIFIED_G1_TRACE_MISSING"
        ]
        disposition, _ = validate_pair(self.task, self.result, self.artifact_root)
        self.assertEqual(disposition, "INCONCLUSIVE")

    def test_hash_mismatch_fails_closed(self):
        artifact = self.artifact_root / "fixture.bin"
        artifact.write_bytes(b"synthetic fixture")
        self.task["artifacts"] = [{
            "artifact_id": "synthetic-input", "role": "reds4_input",
            "custody_state": "VERIFIED", "sha256": "0" * 64, "path": "fixture.bin"
        }]
        with self.assertRaisesRegex(EnvelopeError, "SHA-256 mismatch"):
            validate_pair(self.task, self.result, self.artifact_root)

    def test_path_traversal_fails_closed(self):
        self.task["artifacts"] = [{
            "artifact_id": "synthetic-input", "role": "reds4_input",
            "custody_state": "VERIFIED", "sha256": "0" * 64, "path": "../outside.bin"
        }]
        with self.assertRaisesRegex(EnvelopeError, "escapes artifact root"):
            validate_pair(self.task, self.result, self.artifact_root)

    def test_succeeded_is_not_an_execution_status(self):
        self.result["execution"]["status"] = "SUCCEEDED"
        with self.assertRaises(EnvelopeError):
            validate_pair(self.task, self.result, self.artifact_root)


if __name__ == "__main__":
    unittest.main()
