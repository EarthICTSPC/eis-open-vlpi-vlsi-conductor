"""Deterministic standard-library tests for the synthetic fixture."""

import sys
import unittest
from pathlib import Path

FIXTURE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FIXTURE_ROOT / "src"))

from fixture_target import add_values, classify_count, normalize_label


class FixtureTargetTests(unittest.TestCase):
    def test_add_values(self):
        self.assertEqual(add_values(19, 23), 42)

    def test_normalize_label(self):
        self.assertEqual(normalize_label("  EIS Maker  "), "eis maker")

    def test_classify_count_and_reject_negative(self):
        self.assertEqual(classify_count(0), "empty")
        self.assertEqual(classify_count(7), "non-empty")
        with self.assertRaisesRegex(ValueError, "non-negative"):
            classify_count(-1)


if __name__ == "__main__":
    unittest.main()
