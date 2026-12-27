"""Structural checks for the repository-access evidence schema and template.

These tests check the published schema/template shape using the Python standard
library. They do not claim full JSON Schema Draft 2020-12 validation.
"""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCHEMA = ROOT / "docs/learning/agentized/repository-access/reviewer-evidence.schema.json"
TEMPLATE = ROOT / "docs/learning/agentized/repository-access/reviewer-evidence-template.json"


class EvidenceContractTests(unittest.TestCase):
    def test_schema_is_json_and_declares_required_contract(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("gates", schema["required"])
        gate_schema = schema["properties"]["gates"]
        self.assertEqual(gate_schema["minItems"], 8)
        self.assertEqual(gate_schema["maxItems"], 8)

    def test_template_contains_all_gates_as_not_tested(self):
        template = json.loads(TEMPLATE.read_text(encoding="utf-8"))
        self.assertEqual(template["gate_id"], "EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001")
        self.assertEqual([g["gate"] for g in template["gates"]], [f"R{i}" for i in range(1, 9)])
        self.assertTrue(all(g["status"] == "NOT_TESTED" for g in template["gates"]))
        self.assertTrue(all(g["evidence_state"] == "NOT_TESTED" for g in template["gates"]))


if __name__ == "__main__":
    unittest.main()
