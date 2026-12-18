from __future__ import annotations

import hashlib
import json
import tempfile
import types
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.agents.eis_task_input_custody import evaluate_task_input_custody, validate_custody_receipts


class TaskInputCustodyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.artifacts = [
            ("REDS4_ARCHIVE", "testset_REDS4.tar.gz", b"dataset"),
            ("VRT_001_CHECKPOINT", "vrt.pth", b"checkpoint"),
            ("SPYNET_AUX_CHECKPOINT", "spynet.pth", b"spynet"),
        ]
        manifest_items = []
        self.task_inputs = []
        hashes = []
        for artifact_id, filename, payload in self.artifacts:
            path = self.root / filename
            path.write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            hashes.append(digest)
            manifest_items.append({
                "artifact_id": artifact_id, "filename": filename,
                "expected_size_bytes": len(payload), "sha256": digest,
            })
            self.task_inputs.append({
                "uri": filename, "media_type": "application/octet-stream",
                "sha256": digest, "role": f"custody:{artifact_id}",
            })
        self.manifest = {"artifacts": manifest_items}
        manifest_bytes = json.dumps(self.manifest).encode()
        (self.root / "custody.json").write_bytes(manifest_bytes)
        manifest_digest = hashlib.sha256(manifest_bytes).hexdigest()
        self.task_inputs.append({
            "uri": "custody.json", "media_type": "application/json",
            "sha256": manifest_digest, "role": "custody_manifest",
        })
        self.task = {
            "inputs": self.task_inputs,
            "domain_context": {"input_custody": {
                "manifest_role": "custody_manifest",
                "required_artifact_ids": [item[0] for item in self.artifacts],
            }},
        }
        self.result = {"provenance": {"input_hashes": [*hashes, manifest_digest]}}
        self.rows = [{
            "artifact_id": artifact_id,
            "path": str(self.root / filename),
            "observed_sha256": hashlib.sha256(payload).hexdigest(),
            "observed_size_bytes": len(payload),
            "status": "VERIFIED",
        } for artifact_id, filename, payload in self.artifacts]

    def tearDown(self):
        self.temp.cleanup()

    def test_verifier_pass_is_bound_to_task_and_result(self):
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (self.rows, True)
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, _ = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "ACCEPT")

    def test_extra_manifest_artifact_id_is_rejected(self):
        self.manifest["artifacts"].append({
            "artifact_id": "UNDECLARED_EXTRA",
            "filename": "extra.bin",
            "expected_size_bytes": 0,
            "sha256": "0" * 64,
        })
        manifest_bytes = json.dumps(self.manifest).encode()
        (self.root / "custody.json").write_bytes(manifest_bytes)
        new_digest = hashlib.sha256(manifest_bytes).hexdigest()
        self.task_inputs[-1]["sha256"] = new_digest
        self.result["provenance"]["input_hashes"][-1] = new_digest
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "REJECT")
        self.assertIn("exactly match", reason)

    def test_repeated_non_custody_workload_roles_are_allowed(self):
        self.task_inputs.insert(0, {
            "uri": "frame-001.png", "media_type": "image/png",
            "sha256": "1" * 64, "role": "reds4_input_frame",
        })
        self.task_inputs.insert(1, {
            "uri": "frame-002.png", "media_type": "image/png",
            "sha256": "2" * 64, "role": "reds4_input_frame",
        })
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (self.rows, True)
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "ACCEPT", reason)

    def test_structured_receipts_are_emitted_and_validate(self):
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (self.rows, True)
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "ACCEPT", reason)
        provenance = self.result["provenance"]
        self.assertEqual(provenance["custody_receipt_schema_version"], "EIS-KKA-CUSTODY-RECEIPTS-1.0")
        self.assertEqual(len(provenance["custody_receipts"]), 3)
        self.assertEqual(validate_custody_receipts(self.task, self.result)[0], "ACCEPT")
        by_id = {item["artifact_id"]: item for item in provenance["custody_receipts"]}
        for artifact_id, filename, payload in self.artifacts:
            receipt = by_id[artifact_id]
            self.assertEqual(receipt["role"], f"custody:{artifact_id}")
            self.assertEqual(receipt["path"], filename)
            self.assertEqual(receipt["expected_hash"], hashlib.sha256(payload).hexdigest())
            self.assertEqual(receipt["observed_hash"], hashlib.sha256(payload).hexdigest())
            self.assertEqual(receipt["observed_size"], len(payload))
            self.assertEqual(receipt["outcome"], "VERIFIED")

    def test_missing_duplicate_and_mismatched_receipts_are_rejected(self):
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (self.rows, True)
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "ACCEPT", reason)

        receipts = self.result["provenance"]["custody_receipts"]
        original = list(receipts)
        self.result["provenance"]["custody_receipts"] = original[:2]
        self.assertEqual(validate_custody_receipts(self.task, self.result)[0], "REJECT")
        self.result["provenance"]["custody_receipts"] = original + [dict(original[0])]
        self.assertEqual(validate_custody_receipts(self.task, self.result)[0], "REJECT")
        altered = [dict(item) for item in original]
        altered[0]["observed_hash"] = "0" * 64
        self.result["provenance"]["custody_receipts"] = altered
        self.assertEqual(validate_custody_receipts(self.task, self.result)[0], "REJECT")

    def test_task_digest_disagreement_is_rejected(self):
        self.task["inputs"][0]["sha256"] = "0" * 64
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "REJECT")
        self.assertIn("differs", reason)

    def test_missing_task_digest_is_inconclusive(self):
        self.task["inputs"][0]["sha256"] = None
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("not pinned", reason)

    def test_unpinned_manifest_is_inconclusive(self):
        self.task["inputs"][-1]["sha256"] = None
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("not pinned", reason)

    def test_path_traversal_is_rejected(self):
        self.task["inputs"][0]["uri"] = "../escape.bin"
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "REJECT")
        self.assertIn("path", reason)

    def test_result_provenance_must_include_manifest_hash(self):
        self.result["provenance"]["input_hashes"].pop()
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (self.rows, True)
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("manifest digest", reason)

    def test_missing_staged_asset_is_inconclusive(self):
        (self.root / "vrt.pth").unlink()
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("missing", reason)

    def test_symlinked_staged_asset_is_rejected(self):
        target = self.root / "outside.bin"
        target.write_bytes(b"checkpoint")
        (self.root / "vrt.pth").unlink()
        (self.root / "vrt.pth").symlink_to(target)
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "REJECT")
        self.assertIn("unsafe", reason)

    def test_verifier_hash_mismatch_is_rejected(self):
        bad_rows = [dict(row) for row in self.rows]
        bad_rows[0]["status"] = "HASH_MISMATCH"
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (bad_rows, False)
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "REJECT")
        self.assertIn("HASH_MISMATCH", reason)


    def test_unexpected_verifier_exception_is_inconclusive(self):
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        def explode(manifest, root):
            raise RuntimeError("synthetic verifier crash")
        stub.verify = explode
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("RuntimeError", reason)

    def test_malformed_verifier_completion_flag_is_rejected(self):
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (self.rows, "true")
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "REJECT")
        self.assertIn("malformed", reason)

    def test_missing_pr125_verifier_fails_closed(self):
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": None}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("not present", reason)

    def test_result_provenance_must_include_observed_hashes(self):
        self.result["provenance"]["input_hashes"] = []
        stub = types.ModuleType("scripts.video_g1.verify_reds4_artifact_custody")
        stub.verify = lambda manifest, root: (self.rows, True)
        with patch.dict(sys.modules, {"scripts.video_g1.verify_reds4_artifact_custody": stub}):
            decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("provenance", reason)


if __name__ == "__main__":
    unittest.main()
