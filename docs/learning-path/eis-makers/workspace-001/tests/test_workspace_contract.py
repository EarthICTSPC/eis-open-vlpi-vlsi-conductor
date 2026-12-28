"""Deterministic, standard-library checks for the learner workspace exercise."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[5]
SCHEMA = ROOT / "docs/learning-path/eis-makers/workspace-001/evidence.schema.json"
EXAMPLE = ROOT / "docs/learning-path/eis-makers/workspace-001/evidence.example.json"
COMMAND = "python -m unittest discover -s docs/learning-path/eis-makers/workspace-001/tests -p 'test_*.py' -v"


class LearnerWorkspaceContractTests(unittest.TestCase):
    def test_evidence_schema_is_valid_json_and_versioned(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(schema["properties"]["schema_version"]["const"], "1.0.0")
        self.assertIn("llm_comparison", schema["required"])

    def test_example_record_has_required_top_level_fields(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        record = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(set(record), set(schema["required"]))
        self.assertEqual(record["exercise_id"], "EIS-GITHUB-LEARNER-WORKSPACE-001")
        self.assertEqual(record["schema_version"], "1.0.0")
        self.assertEqual(record["fixture_scope"], "SYNTHETIC_OR_PUBLIC_ONLY")

    def test_execution_contract_is_identical_for_local_and_actions(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        expected = schema["properties"]["execution"]["properties"]["command"]["const"]
        self.assertEqual(expected, COMMAND)
        workflow = (ROOT / ".github/workflows/eis-github-learner-workspace.yml").read_text(encoding="utf-8")
        self.assertIn(COMMAND, workflow)
        self.assertIn("permissions:", workflow)
        self.assertIn("contents: read", workflow)

    def test_public_fork_safety_is_explicit(self):
        guide = (ROOT / "docs/learning-path/eis-makers/EIS-GITHUB-LEARNER-WORKSPACE-001.md").read_text(encoding="utf-8")
        self.assertIn("A learner's workspace belongs to the learner; EIS upstream is not the default destination for learner submissions.", guide)
        self.assertIn("A fork of a public repository is normally public", guide)
        self.assertIn("No pull request to EIS upstream is required.", guide)

    def test_llm_claim_comparison_is_required_and_not_conformance(self):
        guide = (ROOT / "docs/learning-path/eis-makers/EIS-GITHUB-LEARNER-WORKSPACE-001.md").read_text(encoding="utf-8")
        self.assertIn("This comparison is mandatory for completion.", guide)
        self.assertIn("not R1–R8 repository-access conformance evidence", guide)


if __name__ == "__main__":
    unittest.main()
