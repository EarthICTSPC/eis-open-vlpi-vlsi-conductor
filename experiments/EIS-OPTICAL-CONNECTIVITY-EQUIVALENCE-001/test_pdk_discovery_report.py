#!/usr/bin/env python3
"""Acceptance checks for the generated public PDK discovery report."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).parent
REPORT = ROOT / "build" / "pdk_discovery" / "pdk_discovery_report.json"
CATALOG = ROOT / "pdk_discovery_sources.json"

class TestDiscoveryReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))

    def test_all_pinned_sources_are_present_at_exact_revisions(self):
        expected = {s["id"]: (s["repository"], s["commit"]) for s in self.catalog["sources"]}
        actual = {s["id"]: (s["repository"], s["commit"]) for s in self.report["sources"]}
        self.assertEqual(actual, expected)

    def test_candidate_inventory_is_nonempty_and_traceable(self):
        candidates = [c for source in self.report["sources"] for c in source["candidates"]]
        self.assertGreater(len(candidates), 0)
        self.assertEqual(len(candidates), self.report["candidate_count"])
        for c in candidates:
            self.assertTrue(c["source_id"])
            self.assertTrue(c["repository"])
            self.assertEqual(len(c["commit"]), 40)
            self.assertTrue(c["file"])
            self.assertEqual(len(c["file_sha256"]), 64)
            self.assertTrue(c["key_path"])
            self.assertEqual(c["evidence_class"], "SOURCE_REPORTED_CANDIDATE")
            self.assertEqual(c["applicability"], "COMPARATOR_ONLY_PENDING_REVIEW")
            self.assertIsNone(c["target_process_assignment"])

    def test_tian_comparison_accounting_is_complete(self):
        counts = self.report["tian_geometry_comparison_counts"]
        self.assertEqual(sum(counts.values()), self.report["candidate_count"])
        self.assertIn("MATCHES_TIAN_REPORTED_DEVICE_GEOMETRY", counts)
        self.assertIn("DIFFERS_FROM_TIAN_REPORTED_DEVICE_GEOMETRY", counts)
        self.assertIn("NOT_COMPARABLE_UNIT_NOT_EXPLICIT", counts)
        self.assertFalse(self.report["comparator_values_promoted_to_tian"])

    def test_public_run_did_not_access_nda_sources(self):
        self.assertFalse(self.report["nda_inputs_accessed"])
        self.assertEqual(self.report["status"], "DISCOVERY_INVENTORY_COMPLETE_NOT_PDK_QUALIFICATION")

    def test_parse_errors_are_explicitly_counted(self):
        errors = sum(1 for s in self.report["sources"] for f in s["structured_files"] if f["status"] == "PARSE_ERROR")
        self.assertEqual(errors, self.report["parse_error_count"])

if __name__ == "__main__":
    unittest.main()
