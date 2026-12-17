from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from scripts.video_g1.verify_reds4_artifact_custody import verify


class VerifyArtifactCustodyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.payload = b"approved fixture bytes"
        self.file = self.root / "fixture.bin"
        self.file.write_bytes(self.payload)
        self.digest = hashlib.sha256(self.payload).hexdigest()
        self.manifest = {
            "artifacts": [{
                "artifact_id": "FIXTURE",
                "filename": "fixture.bin",
                "expected_size_bytes": len(self.payload),
                "sha256": self.digest,
            }]
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_exact_size_and_hash_pass(self):
        results, complete = verify(self.manifest, self.root)
        self.assertTrue(complete)
        self.assertEqual(results[0]["status"], "VERIFIED")

    def test_missing_file_fails(self):
        results, complete = verify(self.manifest, self.root / "missing")
        self.assertFalse(complete)
        self.assertEqual(results[0]["status"], "MISSING")

    def test_unpinned_hash_is_incomplete(self):
        self.manifest["artifacts"][0]["sha256"] = None
        results, complete = verify(self.manifest, self.root)
        self.assertFalse(complete)
        self.assertEqual(results[0]["status"], "HASH_NOT_PINNED")

    def test_size_mismatch_fails(self):
        self.manifest["artifacts"][0]["expected_size_bytes"] += 1
        results, complete = verify(self.manifest, self.root)
        self.assertFalse(complete)
        self.assertEqual(results[0]["status"], "SIZE_MISMATCH")

    def test_hash_mismatch_fails(self):
        self.manifest["artifacts"][0]["sha256"] = "0" * 64
        results, complete = verify(self.manifest, self.root)
        self.assertFalse(complete)
        self.assertEqual(results[0]["status"], "HASH_MISMATCH")


    def test_path_traversal_is_rejected(self):
        outside = self.root.parent / "outside-fixture.bin"
        outside.write_bytes(self.payload)
        try:
            self.manifest["artifacts"][0]["filename"] = "../outside-fixture.bin"
            results, complete = verify(self.manifest, self.root)
            self.assertFalse(complete)
            self.assertEqual(results[0]["status"], "PATH_UNSAFE")
        finally:
            outside.unlink(missing_ok=True)

    def test_symlink_is_rejected(self):
        target = self.root / "target.bin"
        target.write_bytes(self.payload)
        self.file.unlink()
        self.file.symlink_to(target)
        results, complete = verify(self.manifest, self.root)
        self.assertFalse(complete)
        self.assertEqual(results[0]["status"], "PATH_UNSAFE")

    def test_malformed_digest_is_rejected_as_invalid_manifest(self):
        self.manifest["artifacts"][0]["sha256"] = "not-a-digest"
        with self.assertRaises(ValueError):
            verify(self.manifest, self.root)

    def test_duplicate_artifact_ids_are_rejected(self):
        self.manifest["artifacts"].append(dict(self.manifest["artifacts"][0]))
        with self.assertRaises(ValueError):
            verify(self.manifest, self.root)


if __name__ == "__main__":
    unittest.main()
