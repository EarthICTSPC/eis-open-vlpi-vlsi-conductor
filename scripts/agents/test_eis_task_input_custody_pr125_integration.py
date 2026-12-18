from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.agents.eis_task_input_custody import evaluate_task_input_custody


class RealPR125VerifierIntegrationTests(unittest.TestCase):
    """Exercise the PR #130 adapter against the unmocked PR #125 verifier."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.assets = [
            ("REDS4_ARCHIVE", "reds4.fixture", b"synthetic REDS4 fixture"),
            ("VRT_001_CHECKPOINT", "vrt.fixture", b"synthetic VRT checkpoint"),
            ("SPYNET_AUX_CHECKPOINT", "spynet.fixture", b"synthetic SpyNet checkpoint"),
        ]
        manifest_items = []
        self.asset_hashes = {}
        for artifact_id, filename, payload in self.assets:
            (self.root / filename).write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            self.asset_hashes[artifact_id] = digest
            manifest_items.append({
                "artifact_id": artifact_id,
                "filename": filename,
                "expected_size_bytes": len(payload),
                "sha256": digest,
            })
        self.manifest = {"artifacts": manifest_items}
        manifest_bytes = json.dumps(self.manifest, sort_keys=True).encode("utf-8")
        (self.root / "custody.json").write_bytes(manifest_bytes)
        self.manifest_digest = hashlib.sha256(manifest_bytes).hexdigest()
        self.task = {
            "inputs": [
                {
                    "uri": "custody.json",
                    "media_type": "application/json",
                    "sha256": self.manifest_digest,
                    "role": "custody_manifest",
                },
                *[
                    {
                        "uri": filename,
                        "media_type": "application/octet-stream",
                        "sha256": self.asset_hashes[artifact_id],
                        "role": f"custody:{artifact_id}",
                        "expected_size_bytes": len(payload),
                    }
                    for artifact_id, filename, payload in self.assets
                ],
            ],
            "domain_context": {
                "input_custody": {
                    "manifest_role": "custody_manifest",
                    "required_artifact_ids": [
                        "REDS4_ARCHIVE",
                        "VRT_001_CHECKPOINT",
                        "SPYNET_AUX_CHECKPOINT",
                    ],
                }
            },
        }
        self.result = {
            "provenance": {
                "input_hashes": [self.manifest_digest, *self.asset_hashes.values()]
            }
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_adapter_invokes_real_pr125_verifier_and_accepts_exact_fixture_bytes(self):
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "ACCEPT", reason)
        self.assertIn("PR #125 verified", reason)

    def test_real_pr125_hash_mismatch_is_rejected_through_adapter(self):
        (self.root / "vrt.fixture").write_bytes(b"Xynthetic VRT checkpoint")  # same size; isolate SHA-256 mismatch
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "REJECT")
        self.assertIn("HASH_MISMATCH", reason)

    def test_missing_staged_bytes_remain_inconclusive(self):
        (self.root / "spynet.fixture").unlink()
        decision, reason = evaluate_task_input_custody(self.task, self.result, self.root)
        self.assertEqual(decision, "INCONCLUSIVE")
        self.assertIn("missing", reason)


if __name__ == "__main__":
    unittest.main()
