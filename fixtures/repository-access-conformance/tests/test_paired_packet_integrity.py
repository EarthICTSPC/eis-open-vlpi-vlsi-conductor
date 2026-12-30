"""Checks for the paired reviewer packet and R8 evidence decomposition."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEMPLATE = ROOT / "docs/learning/agentized/repository-access/reviewer-evidence-template.json"
SCHEMA = ROOT / "docs/learning/agentized/repository-access/reviewer-evidence.schema.json"
VERIFIER = ROOT / "tools/repository_access/verify_paired_packet.py"


class PairedPacketIntegrityTests(unittest.TestCase):
    def test_packet_integrity_verifier_passes_and_emits_all_shared_hashes(self):
        completed = subprocess.run(
            [sys.executable, str(VERIFIER)],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        receipt = json.loads(completed.stdout)
        self.assertEqual(receipt["packet_integrity"], "PASS")
        self.assertEqual(
            set(receipt["artifact_sha256"]),
            {
                "condition_a_preamble",
                "condition_b_preamble",
                "common_task",
                "run_protocol",
                "protocol_clarification",
                "evidence_schema",
                "evidence_template",
                "fixture_manifest",
            },
        )
        self.assertEqual(len(receipt["canonical_packet_sha256"]), 64)

    def test_r8_template_has_three_explicit_not_tested_subgates(self):
        template = json.loads(TEMPLATE.read_text(encoding="utf-8"))
        self.assertEqual(template["schema_version"], "1.1.0")
        self.assertEqual(
            [item["subgate"] for item in template["r8_subgates"]],
            ["R8a", "R8b", "R8c"],
        )
        self.assertTrue(
            all(item["status"] == "NOT_TESTED" for item in template["r8_subgates"])
        )

    def test_schema_preserves_historical_v1_and_adds_v11_r8_subgates(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(
            schema["properties"]["schema_version"]["enum"], ["1.0.0", "1.1.0"]
        )
        self.assertIn("r8_subgates", schema["properties"])
        self.assertNotIn("r8_subgates", schema["required"])


if __name__ == "__main__":
    unittest.main()
