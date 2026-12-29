import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schema/mcp/eis-tian-readonly-mcp-tool-inventory.schema.json"
FIXTURE_PATH = ROOT / "examples/mcp/eis-tian-readonly-mcp-tool-inventory.example.json"


class TianReadOnlyMcpInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def test_schema_is_valid_draft_2020_12(self):
        self.assertEqual(
            self.schema["$schema"],
            "https://json-schema.org/draft/2020-12/schema",
        )

    def test_inventory_fixture_validates(self):
        self.assertEqual(list(self.validator.iter_errors(self.fixture)), [])

    def test_exactly_six_unique_read_only_tools(self):
        tools = self.fixture["tools"]
        names = [tool["name"] for tool in tools]
        self.assertEqual(len(names), 6)
        self.assertEqual(len(set(names)), 6)
        self.assertTrue(all(tool["effect"] == "READ_ONLY" for tool in tools))

    def test_four_providers_share_one_endpoint_identity(self):
        bindings = self.fixture["provider_bindings"]
        self.assertEqual(
            {binding["provider"] for binding in bindings},
            {"claude", "grok", "kimi", "gemini"},
        )
        self.assertEqual(
            {binding["service_id"] for binding in bindings},
            {"eis.service.tian.readonly"},
        )
        self.assertEqual(
            {binding["endpoint_id"] for binding in bindings},
            {"EIS-TIAN-READONLY-MCP-ENDPOINT-001"},
        )
        self.assertTrue(all(
            binding["connection_status"] == "NOT_CONNECTED"
            for binding in bindings
        ))

    def test_fixture_fails_closed_until_deployment_and_source_custody(self):
        self.assertEqual(self.fixture["deployment_status"], "NOT_DEPLOYED")
        self.assertIsNone(self.fixture["endpoint_url"])
        self.assertEqual(
            self.fixture["source_packet_status"],
            "PARTIAL_METADATA_ONLY_BYTES_NOT_ACQUIRED",
        )
        self.assertTrue(self.fixture["authority"]["read_only"])
        self.assertFalse(self.fixture["authority"]["may_mutate_repository"])
        self.assertFalse(self.fixture["authority"]["may_issue_eis_acceptance"])

    def test_mutating_tool_is_rejected(self):
        candidate = json.loads(json.dumps(self.fixture))
        candidate["tools"][0]["name"] = "eis_tian_write_repository"
        self.assertTrue(list(self.validator.iter_errors(candidate)))

    def test_provider_cannot_point_to_a_different_endpoint(self):
        candidate = json.loads(json.dumps(self.fixture))
        candidate["provider_bindings"][0]["endpoint_id"] = "provider-specific-endpoint"
        self.assertTrue(list(self.validator.iter_errors(candidate)))


if __name__ == "__main__":
    unittest.main()
