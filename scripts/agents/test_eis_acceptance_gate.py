import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from eis_acceptance_gate import evaluate, theorem_type_sha256

COMMIT = "a" * 40
TASK_ID = "FM-2026-001"
STAMP = "2026-12-16T00:00:00Z"


def base_result(task_id=TASK_ID, worker="formal_methods"):
    evidence = []
    for evidence_id, evidence_type, classification in (
        ("E-BUILD", "lean_build", "FORMALLY_PROVED"),
        ("E-AXIOMS", "axiom_check", "FORMALLY_PROVED"),
        ("E-CI", "ci_run", "DERIVED"),
    ):
        evidence.append({
            "evidence_id": evidence_id,
            "evidence_type": evidence_type,
            "claim": evidence_type + " evidence recorded",
            "classification": classification,
            "source": "EIS Step 5 CI fixture",
            "artifact": {"uri": "fixture://evidence", "media_type": "text/plain"},
            "tool": "known-answer-test",
            "input_hashes": [],
            "timestamp": STAMP,
            "limitations": [],
        })
    return {
        "task_id": task_id,
        "attempt_id": "A1",
        "worker_id": worker,
        "worker_version": "local-reference-001",
        "status": "SUCCEEDED",
        "started_at": STAMP,
        "finished_at": STAMP,
        "outputs": [],
        "evidence": evidence,
        "provenance": {
            "input_hashes": [],
            "source_revisions": [COMMIT],
            "environment": {"worker_claimed_acceptance": True},
        },
        "assumptions": [],
        "uncertainties": [],
        "resource_usage": {
            "elapsed_time": {"value": 1, "unit": "s"},
            "compute": {"value": 1, "unit": "runner"},
            "memory": {"value": 1, "unit": "MiB"},
            "cost": {"value": 0, "unit": "USD"},
        },
        "unresolved_obligations": [],
    }


def fm_task():
    return {
        "task_id": TASK_ID,
        "contract_id": "EIS-LEAN-TOKEN-UNIQUENESS",
        "contract_version": "0.1.0",
        "assigned_worker": "formal_methods",
        "agent_type": "formal_methods",
        "declared_commit": COMMIT,
        "theorem_type_sha256": theorem_type_sha256(),
    }


def make_fm_artifacts(root: Path, result: dict, source=None):
    files = {
        "lean_build_log": ("Build completed successfully.\n", "text/plain"),
        "lean_axiom_audit": (
            "'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound]\n",
            "text/plain",
        ),
        "lean_source": (
            source or (
                "theorem nodup_append_singleton {α : Type} [DecidableEq α]\n"
                "    {xs : List α} {x : α}\n"
                "    (hxs : xs.Nodup) (hfresh : x ∉ xs) :\n"
                "    (xs ++ [x]).Nodup := by\n  exact hxs\n"
            ),
            "text/plain",
        ),
    }
    result["outputs"] = []
    for role, (content, media_type) in files.items():
        path = root / f"{role}.txt"
        path.write_text(content, encoding="utf-8")
        result["outputs"].append({
            "role": role,
            "uri": path.name,
            "media_type": media_type,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })


def ci(conclusion="success", commit=COMMIT):
    return {"run_id": "12345", "commit_sha": commit, "conclusion": conclusion, "workflow": "step5"}


def workload_task():
    return {
        "task_id": "WL-2026-001",
        "contract_id": "EIS-VRT-REDS4-KKA-OPERATOR",
        "contract_version": "0.1.0",
        "assigned_worker": "workload_software",
        "agent_type": "workload_software",
    }


def workload_evidence(classification):
    return [{
        "evidence_id": "E-WORKLOAD",
        "evidence_type": "metric_log" if classification == "MEASURED" else "source_trace",
        "claim": "REDS4 workload evidence",
        "classification": classification,
        "source": "EIS VRT/REDS4 trace",
        "artifact": {"uri": "fixture://workload", "media_type": "application/json"},
        "tool": "workload-fixture",
        "input_hashes": [],
        "timestamp": STAMP,
        "limitations": [],
    }]


class AcceptanceGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_formal_methods_accepts_only_verified_green_commit(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "ACCEPT")

    def test_red_lean_ci_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci("failure"))["decision"], "REJECT")

    def test_ci_commit_mismatch_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci(commit="b" * 40))["decision"], "REJECT")

    def test_sorry_axiom_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        audit = self.root / "lean_axiom_audit.txt"
        audit.write_text("'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound, sorryAx]\n")
        result["outputs"][1]["sha256"] = hashlib.sha256(audit.read_bytes()).hexdigest()
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_new_non_kernel_axiom_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        audit = self.root / "lean_axiom_audit.txt"
        audit.write_text("'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound, EIS.untrustedAxiom]\n")
        result["outputs"][1]["sha256"] = hashlib.sha256(audit.read_bytes()).hexdigest()
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_changed_theorem_statement_is_rejected(self):
        result = base_result()
        changed = (
            "theorem nodup_append_singleton {α : Type} [DecidableEq α]\n"
            "    {xs : List α} {x : α}\n"
            "    (hxs : xs.Nodup) :\n"
            "    (xs ++ [x]).Nodup := by\n  exact hxs\n"
        )
        make_fm_artifacts(self.root, result, source=changed)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_artifact_hash_mismatch_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        result["outputs"][0]["sha256"] = "0" * 64
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_missing_ci_is_inconclusive_not_worker_accepted(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root)["decision"], "INCONCLUSIVE")

    def test_worker_acceptance_claim_has_no_authority(self):
        result = base_result()
        result["provenance"]["environment"]["worker_claimed_acceptance"] = True
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "ACCEPT")
        result["outputs"][1]["sha256"] = "0" * 64
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")


    def test_local_open_weight_worker_requires_and_accepts_model_provenance(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        env = result["provenance"]["environment"]
        env.update({
            "worker_kind": "llm",
            "compute_profile": "local_open_weights",
            "model_id": "example-open-weight-model",
            "model_license": "Apache-2.0",
            "model_weight_sha256": "4" * 64,
            "prompt_sha256": "3" * 64,
        })
        result["resource_usage"]["other"] = {
            "energy_joules_estimate": {"value": 120.0, "unit": "J"},
            "bytes_transferred": {"value": 4096, "unit": "bytes"},
        }
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "ACCEPT")

    def test_llm_without_license_or_prompt_provenance_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        result["provenance"]["environment"]["worker_kind"] = "llm"
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_missing_provenance_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        del result["provenance"]["environment"]
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_stale_contract_version_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        task = fm_task()
        task["contract_version"] = "0.0.9"
        self.assertEqual(evaluate(task, result, self.root, ci())["decision"], "REJECT")

    def test_unresolved_obligation_yields_needs_followup(self):
        result = base_result()
        result["unresolved_obligations"] = ["global token-ID uniqueness"]
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "NEEDS_FOLLOWUP")

    def test_workload_claim_without_softmax_map_is_rejected(self):
        task = workload_task()
        result = base_result("WL-2026-001", "workload_software")
        result["provenance"]["environment"]["claims_no_softmax_lowering"] = True
        self.assertEqual(evaluate(task, result, self.root)["decision"], "REJECT")

    def test_workload_without_runtime_baseline_is_inconclusive(self):
        task = workload_task()
        result = base_result("WL-2026-001", "workload_software")
        result["outputs"] = []
        result["evidence"] = workload_evidence("SOURCE_REPORTED")
        self.assertEqual(evaluate(task, result, self.root)["decision"], "INCONCLUSIVE")

    def test_workload_accepts_measured_complete_artifacts(self):
        task = workload_task()
        result = base_result("WL-2026-001", "workload_software")
        result["evidence"] = workload_evidence("MEASURED")
        payloads = {
            "operator_graph": {"nodes": ["QK-score"]},
            "softmax_sites": ["stage1.attention.softmax"],
            "kka_substitution_map": {"stage1.attention.softmax": {"replacement": "KKA", "approximation": "declared"}},
            "baseline_metrics": {
                "checkpoint_sha256": "1" * 64,
                "dataset_manifest_sha256": "2" * 64,
                "metrics": {
                    "psnr": {"value": 30.0, "unit": "dB", "definition": "peak signal-to-noise ratio"},
                    "ssim": {"value": 0.9, "unit": "dimensionless", "definition": "structural similarity"},
                    "lpips": {"value": 0.1, "unit": "dimensionless", "definition": "learned perceptual image patch similarity"},
                },
            },
        }
        result["outputs"] = []
        for role, payload in payloads.items():
            path = self.root / f"{role}.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            result["outputs"].append({
                "role": role,
                "uri": path.name,
                "media_type": "application/json",
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            })
        self.assertEqual(evaluate(task, result, self.root)["decision"], "ACCEPT")

    def test_artifact_path_traversal_is_rejected(self):
        result = base_result()
        result["outputs"] = [{"role": "x", "uri": "../outside", "media_type": "text/plain", "sha256": "0" * 64}]
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")


if __name__ == "__main__":
    unittest.main(verbosity=2)
