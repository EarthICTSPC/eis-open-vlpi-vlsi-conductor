import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schema/service/eis-specialist-capability-profile.schema.json"
EXAMPLE_PATH = ROOT / "examples/mcp/synthetic-specialist-capability-profile.example.json"
TIAN_TEMPLATE_PATH = ROOT / "examples/mcp/eis-tian-specialist-capability-template.example.json"
PROVIDER_PROFILE_PATHS = {
    "claude": ROOT / "examples/mcp/eis-tian-specialist-claude-capability-profile.example.json",
    "grok": ROOT / "examples/mcp/eis-tian-specialist-grok-capability-profile.example.json",
    "kimi": ROOT / "examples/mcp/eis-tian-specialist-kimi-capability-profile.example.json",
    "gemini": ROOT / "examples/mcp/eis-tian-specialist-gemini-capability-profile.example.json",
}


class SpecialistCapabilityProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.example = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
        cls.tian_template = json.loads(TIAN_TEMPLATE_PATH.read_text(encoding="utf-8"))
        cls.provider_profiles = {
            name: json.loads(path.read_text(encoding="utf-8"))
            for name, path in PROVIDER_PROFILE_PATHS.items()
        }
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def test_schema_is_valid_draft_2020_12(self):
        self.assertEqual(
            self.schema["$schema"],
            "https://json-schema.org/draft/2020-12/schema",
        )

    def test_synthetic_example_is_valid(self):
        self.assertEqual(list(self.validator.iter_errors(self.example)), [])

    def test_tian_specialist_template_is_valid_and_unqualified(self):
        self.assertEqual(list(self.validator.iter_errors(self.tian_template)), [])
        self.assertEqual(self.tian_template["service_id"], "eis.specialist.tian")
        self.assertEqual(self.tian_template["capability_status"]["mcp_server"]["status"], "UNKNOWN")
        self.assertTrue(all(
            item["status"] == "UNKNOWN"
            for item in self.tian_template["operations"].values()
        ))

    def test_all_provider_cards_validate_and_remain_unqualified(self):
        expected = {
            "claude": "eis.specialist.tian.claude",
            "grok": "eis.specialist.tian.grok",
            "kimi": "eis.specialist.tian.kimi",
            "gemini": "eis.specialist.tian.gemini",
        }
        for provider, profile in self.provider_profiles.items():
            with self.subTest(provider=provider):
                self.assertEqual(list(self.validator.iter_errors(profile)), [])
                self.assertEqual(profile["service_id"], expected[provider])
                self.assertEqual(profile["capability_status"]["mcp_server"]["status"], "UNKNOWN")
                self.assertTrue(all(
                    item["status"] == "UNKNOWN"
                    for item in profile["operations"].values()
                ))
                self.assertEqual(profile["model"], "UNASSIGNED")

    def test_missing_required_service_identity_is_rejected(self):
        candidate = copy.deepcopy(self.example)
        del candidate["service_id"]
        self.assertTrue(list(self.validator.iter_errors(candidate)))

    def test_unknown_capability_state_is_rejected(self):
        candidate = copy.deepcopy(self.example)
        candidate["capability_status"]["mcp_server"]["status"] = "PASS"
        self.assertTrue(list(self.validator.iter_errors(candidate)))

    def test_unrecognized_top_level_field_is_rejected(self):
        candidate = copy.deepcopy(self.example)
        candidate["eis_acceptance"] = "accepted"
        self.assertTrue(list(self.validator.iter_errors(candidate)))

    def test_credential_material_field_is_rejected(self):
        candidate = copy.deepcopy(self.example)
        candidate["token"] = "must-never-be-present"
        self.assertTrue(list(self.validator.iter_errors(candidate)))


if __name__ == "__main__":
    unittest.main()
