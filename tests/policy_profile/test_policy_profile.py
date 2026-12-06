from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/policy_profile"))

from validate_policy import FIXTURE_DIR, evaluate_request, load_json, validate_profile  # noqa: E402


class PolicyProfileConformanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.edu = load_json(FIXTURE_DIR / "edu-synthetic.json")
        self.com = load_json(FIXTURE_DIR / "com-synthetic.json")
        self.massive = load_json(FIXTURE_DIR / "in-house-massive-synthetic.json")

    def test_all_synthetic_profiles_match_schema(self) -> None:
        for path in FIXTURE_DIR.glob("*.json"):
            with self.subTest(profile=path.name):
                self.assertEqual(validate_profile(load_json(path)), [])

    def test_missing_mandatory_security_property_fails_schema(self) -> None:
        invalid = json.loads(json.dumps(self.edu))
        del invalid["cryptography"]["encryption_in_use"]
        self.assertTrue(validate_profile(invalid))

    def test_unknown_peer_is_denied(self) -> None:
        request = {"peer": "unknown-peer", "workload_class": "EDU-SMALL", "destination": "edu-peer-a", "data_classification": "public"}
        self.assertEqual(evaluate_request(self.edu, request), "DENY")

    def test_prohibited_transfer_is_denied(self) -> None:
        request = {"peer": "edu-peer-a", "workload_class": "EDU-SMALL", "destination": "unapproved-region", "data_classification": "public"}
        self.assertEqual(evaluate_request(self.edu, request), "DENY")

    def test_required_encryption_in_use_profile_is_enforced(self) -> None:
        request = {"peer": "com-peer-a", "workload_class": "COM-LARGE", "destination": "com-region-a", "data_classification": "confidential"}
        self.assertEqual(evaluate_request(self.com, request), "DENY")
        request["encryption_in_use_profile"] = "synthetic-cc-isolated"
        self.assertEqual(evaluate_request(self.com, request), "ALLOW")

    def test_in_house_massive_remote_execution_is_denied(self) -> None:
        request = {"peer": "unknown", "workload_class": "CODESIGN-MASSIVE", "destination": "in-house-site-a", "data_classification": "restricted", "remote_execution": "true"}
        self.assertEqual(evaluate_request(self.massive, request), "DENY")

    def test_profiles_express_different_operator_policies(self) -> None:
        self.assertNotEqual(self.edu["jurisdiction"], self.com["jurisdiction"])
        self.assertNotEqual(self.com["cryptography"]["encryption_in_use"], self.massive["cryptography"]["encryption_in_use"])
        self.assertEqual(self.massive["federation"]["remote_execution"], "deny")


if __name__ == "__main__":
    unittest.main(verbosity=2)
