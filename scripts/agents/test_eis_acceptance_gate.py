import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from eis_acceptance_gate import evaluate, theorem_type_sha256

COMMIT = "a" * 40
TASK_ID = "FM-2026-001"


def put(root: Path, name: str, content: str):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return {
        "role": name.split("/")[-1].split(".")[0],
        "uri": name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def base_result(task_id=TASK_ID, worker="formal_methods"):
    return {
        "task_id": task_id,
        "attempt_id": "A1",
        "worker_id": worker,
        "worker_version": "local-reference-001",
        "status": "SUCCEEDED",
        "outputs": [],
        "evidence": [{"evidence_id": "E1", "classification": "FORMALLY_PROVED"}],
        "provenance": {
            "input_hashes": [],
            "source_revisions": [COMMIT],
            "environment": {},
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
        "acceptance_pass": True,
    }


def fm_task():
    return {
        "task_id": TASK_ID,
        "assigned_worker": "formal_methods",
        "agent_type": "formal_methods",
        "declared_commit": COMMIT,
        "theorem_type_sha256": theorem_type_sha256(),
    }


def make_fm_artifacts(root: Path, result: dict, source=None):
    files = {
        "lean_build_log": "Build completed successfully.\n",
        "lean_axiom_audit": "'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound]\n",
        "lean_source": source or (
            "theorem nodup_append_singleton {α : Type} [DecidableEq α]\n"
            "    {xs : List α} {x : α}\n"
            "    (hxs : xs.Nodup) (hfresh : x ∉ xs) :\n"
            "    (xs ++ [x]).Nodup := by\n  exact hxs\n"
        ),
    }
    result["outputs"] = []
    for role, content in files.items():
        path = root / f"{role}.txt"
        path.write_text(content, encoding="utf-8")
        result["outputs"].append({
            "role": role,
            "uri": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })


def ci(conclusion="success", commit=COMMIT):
    return {"run_id": "12345", "commit_sha": commit, "conclusion": conclusion, "workflow": "step5"}


class AcceptanceGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_formal_methods_accepts_only_verified_green_commit(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        decision = evaluate(fm_task(), result, self.root, ci())
        self.assertEqual(decision["decision"], "ACCEPT")

    def test_red_lean_ci_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci("failure"))["decision"], "REJECT")

    def test_ci_commit_mismatch_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci(commit="b" * 40))["decision"], "REJECT")

    def test_unexpected_axiom_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        audit = self.root / "lean_axiom_audit.txt"
        audit.write_text("'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [sorryAx]\n")
        result["outputs"][1]["sha256"] = hashlib.sha256(audit.read_bytes()).hexdigest()
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")


    def test_new_non_kernel_axiom_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        audit = self.root / "lean_axiom_audit.txt"
        audit.write_text("'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound, EIS.untrustedAxiom]\\n")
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

    def test_worker_acceptance_flag_has_no_authority(self):
        result = base_result()
        result["acceptance_pass"] = True
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "ACCEPT")
        # The decision follows the independently verified evidence, not the flag.
        result["outputs"][1]["sha256"] = "0" * 64
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_missing_provenance_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        del result["provenance"]["environment"]
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_unresolved_obligation_yields_needs_followup(self):
        result = base_result()
        result["unresolved_obligations"] = ["global token-ID uniqueness"]
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "NEEDS_FOLLOWUP")

    def test_workload_claim_without_softmax_map_is_rejected(self):
        task = {"task_id": "WL-2026-001", "assigned_worker": "workload_software", "agent_type": "workload_software"}
        result = base_result("WL-2026-001", "workload_software")
        result["provenance"]["environment"]["claims_no_softmax_lowering"] = True
        result["outputs"] = []
        self.assertEqual(evaluate(task, result, self.root)["decision"], "REJECT")

    def test_workload_without_runtime_baseline_is_inconclusive(self):
        task = {"task_id": "WL-2026-001", "assigned_worker": "workload_software", "agent_type": "workload_software"}
        result = base_result("WL-2026-001", "workload_software")
        result["outputs"] = []
        result["evidence"] = [{"evidence_id": "SRC1", "classification": "SOURCE_REPORTED"}]
        self.assertEqual(evaluate(task, result, self.root)["decision"], "INCONCLUSIVE")

    def test_workload_accepts_measured_complete_artifacts(self):
        task = {"task_id": "WL-2026-001", "assigned_worker": "workload_software", "agent_type": "workload_software"}
        result = base_result("WL-2026-001", "workload_software")
        result["evidence"] = [{"evidence_id": "M1", "classification": "MEASURED"}]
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
            result["outputs"].append({"role": role, "uri": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        self.assertEqual(evaluate(task, result, self.root)["decision"], "ACCEPT")

    def test_artifact_path_traversal_is_rejected(self):
        result = base_result()
        result["outputs"] = [{"role": "x", "uri": "../outside", "sha256": "0" * 64}]
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")


if __name__ == "__main__":
    unittest.main(verbosity=2)
