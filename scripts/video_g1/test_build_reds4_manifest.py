from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.video_g1.build_reds4_manifest import ManifestError, build_manifest


class Reds4ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.lq = self.root / "sharp_bicubic"
        self.gt = self.root / "GT"
        self.clips = ("000", "011", "015", "020")
        for root in (self.lq, self.gt):
            for clip in self.clips:
                (root / clip).mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def add_pair(self, clip, frame="00000000", lq_bytes=b"input", gt_bytes=b"target"):
        (self.lq / clip / f"{frame}.png").write_bytes(lq_bytes)
        (self.gt / clip / f"{frame}.png").write_bytes(gt_bytes)

    def test_valid_manifest_is_deterministic_and_hashes_both_sides(self):
        for clip in self.clips:
            self.add_pair(clip)
        first = build_manifest(self.lq, self.gt, self.clips, 1)
        second = build_manifest(self.lq, self.gt, self.clips, 1)
        self.assertEqual(first, second)
        self.assertEqual(first["paired_frame_count"], 4)
        self.assertEqual(first["records"][0]["input"]["bytes"], 5)
        self.assertEqual(len(first["records"][0]["input"]["sha256"]), 64)
        self.assertEqual(len(first["records"][0]["ground_truth"]["sha256"]), 64)

    def test_missing_ground_truth_pair_rejected(self):
        for clip in self.clips:
            self.add_pair(clip)
        (self.gt / "011" / "00000000.png").unlink()
        with self.assertRaisesRegex(ManifestError, "path mismatch"):
            build_manifest(self.lq, self.gt, self.clips, 1)

    def test_missing_frame_count_rejected(self):
        for clip in self.clips[:-1]:
            self.add_pair(clip)
        with self.assertRaisesRegex(ManifestError, "expected 1"):
            build_manifest(self.lq, self.gt, self.clips, 1)

    def test_unexpected_clip_rejected(self):
        for clip in self.clips:
            self.add_pair(clip)
        (self.lq / "999").mkdir()
        (self.lq / "999" / "00000000.png").write_bytes(b"unexpected")
        with self.assertRaisesRegex(ManifestError, "outside expected"):
            build_manifest(self.lq, self.gt, self.clips, 1)

    def test_manifest_digest_changes_when_file_bytes_change(self):
        for clip in self.clips:
            self.add_pair(clip)
        first = build_manifest(self.lq, self.gt, self.clips, 1)["manifest_sha256"]
        (self.lq / "000" / "00000000.png").write_bytes(b"changed")
        second = build_manifest(self.lq, self.gt, self.clips, 1)["manifest_sha256"]
        self.assertNotEqual(first, second)

    def test_duplicate_frame_identifier_rejected(self):
        for clip in self.clips:
            self.add_pair(clip)
        (self.lq / "000" / "00000000.jpg").write_bytes(b"duplicate format")
        (self.gt / "000" / "00000000.jpg").write_bytes(b"duplicate format")
        with self.assertRaisesRegex(ManifestError, "duplicate frame identifiers"):
            build_manifest(self.lq, self.gt, self.clips, 1)


if __name__ == "__main__":
    unittest.main()
