from __future__ import annotations

import asyncio
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, validate
from mcp import Client

ROOT = Path(__file__).resolve().parents[2]
SERVER_PATH = ROOT / "services/tian-readonly-mcp/server.py"
SPEC = importlib.util.spec_from_file_location("eis_tian_readonly_mcp_server", SERVER_PATH)
SERVER_MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = SERVER_MODULE
SPEC.loader.exec_module(SERVER_MODULE)

ASSIGNMENT_PATH = SERVER_MODULE.ASSIGNMENT_PATH
BOUNDARY_PATH = SERVER_MODULE.BOUNDARY_PATH
MANIFEST_PATH = SERVER_MODULE.MANIFEST_PATH
OUTPUT_CONTRACT_PATH = SERVER_MODULE.OUTPUT_CONTRACT_PATH
SOURCE_IDS = SERVER_MODULE.SOURCE_IDS
TOOLS = SERVER_MODULE.TOOLS
mcp = SERVER_MODULE.mcp


def validate_output(tool_name, data):
    schema_path = ROOT / "schema/mcp/tools" / f"{tool_name}.output.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validate(instance=data, schema=schema)


def payload(result):
    if result.structured_content is not None:
        return result.structured_content
    if result.content and getattr(result.content[0], "text", None):
        return json.loads(result.content[0].text)
    raise AssertionError("MCP tool result contained neither structured content nor JSON text")


class TianReadOnlyMcpServerTests(unittest.TestCase):
    def test_server_advertises_exactly_six_read_only_tools(self):
        async def run():
            async with Client(mcp) as client:
                listing = await client.list_tools()
                self.assertEqual({tool.name for tool in listing.tools}, set(TOOLS))
                self.assertEqual(len(listing.tools), 6)
                for tool in listing.tools:
                    self.assertIsInstance(tool.input_schema, dict)
                    self.assertEqual(tool.input_schema.get("type"), "object")
                    self.assertNotIn("url", tool.input_schema.get("properties", {}))
                    self.assertNotIn("path", tool.input_schema.get("properties", {}))
        asyncio.run(run())

    def test_describe_service_declares_read_only_and_no_acceptance(self):
        async def run():
            async with Client(mcp) as client:
                result = await client.call_tool("eis_tian_describe_service", {})
                self.assertFalse(result.is_error)
                data = payload(result)
                validate_output("eis_tian_describe_service", data)
                self.assertEqual(data["service_id"], "eis.service.tian.readonly")
                self.assertEqual(data["endpoint_id"], "EIS-TIAN-READONLY-MCP-ENDPOINT-001")
                self.assertEqual(data["tools"], TOOLS)
                self.assertTrue(data["authority"]["read_only"])
                self.assertFalse(data["authority"]["may_mutate_repository"])
                self.assertFalse(data["authority"]["may_issue_eis_acceptance"])
                self.assertEqual(data["mcp_sdk_version"], "2.4.0")
        asyncio.run(run())

    def test_assignment_and_boundary_content_hashes_are_exact(self):
        async def run():
            async with Client(mcp) as client:
                for name, path, artifact_id in [
                    ("eis_tian_get_assignment", ASSIGNMENT_PATH, "EIS-TIAN-PHYSICS-TRANSCRIPTION-001"),
                    ("eis_tian_get_operator_boundary", BOUNDARY_PATH, "EIS-KKA-OPERATOR-BOUNDARY-001"),
                ]:
                    result = await client.call_tool(name, {})
                    self.assertFalse(result.is_error)
                    data = payload(result)
                    validate_output(name, data)
                    raw = (ROOT / path).read_bytes()
                    self.assertEqual(data["artifact_id"], artifact_id)
                    self.assertEqual(data["byte_count"], len(raw))
                    self.assertEqual(data["sha256"], hashlib.sha256(raw).hexdigest())
                    self.assertEqual(data["content"], raw.decode("utf-8"))
        asyncio.run(run())

    def test_source_manifest_digest_and_dispatch_gate_fail_closed(self):
        async def run():
            async with Client(mcp) as client:
                result = await client.call_tool("eis_tian_get_source_manifest", {})
                self.assertFalse(result.is_error)
                data = payload(result)
                validate_output("eis_tian_get_source_manifest", data)
                raw = (ROOT / MANIFEST_PATH).read_bytes()
                self.assertEqual(data["sha256"], hashlib.sha256(raw).hexdigest())
                self.assertEqual(data["byte_count"], len(raw))
                self.assertEqual(data["status"], "PARTIAL_METADATA_ONLY_BYTES_NOT_ACQUIRED")
                self.assertFalse(data["dispatch_allowed"])
        asyncio.run(run())

    def test_allowlisted_source_ids_return_explicit_blocked_metadata(self):
        async def run():
            async with Client(mcp) as client:
                for source_id in sorted(SOURCE_IDS):
                    result = await client.call_tool(
                        "eis_tian_get_source_document", {"source_id": source_id}
                    )
                    self.assertFalse(result.is_error)
                    data = payload(result)
                    validate_output("eis_tian_get_source_document", data)
                    self.assertEqual(data["source_id"], source_id)
                    self.assertEqual(data["status"], "BLOCKED_BYTES_NOT_ACQUIRED")
                    self.assertIsNone(data["content"])
                    self.assertIsNone(data["sha256"])
                    self.assertFalse(data["dispatch_allowed"])
        asyncio.run(run())

    def test_unknown_source_id_is_rejected(self):
        async def run():
            async with Client(mcp) as client:
                result = await client.call_tool(
                    "eis_tian_get_source_document",
                    {"source_id": "https://attacker.invalid/file.pdf"},
                )
                self.assertTrue(result.is_error)
        asyncio.run(run())

    def test_output_contract_is_pinned_and_contains_required_boundaries(self):
        async def run():
            async with Client(mcp) as client:
                result = await client.call_tool("eis_tian_get_output_contract", {})
                self.assertFalse(result.is_error)
                data = payload(result)
                validate_output("eis_tian_get_output_contract", data)
                raw = (ROOT / OUTPUT_CONTRACT_PATH).read_bytes()
                self.assertEqual(data["sha256"], hashlib.sha256(raw).hexdigest())
                self.assertEqual(data["byte_count"], len(raw))
                self.assertIn("equation_transcription", data["contract"]["required_sections"])
                self.assertIn("Do not claim exact conventional SoftMax equivalence.", data["contract"]["rules"])
        asyncio.run(run())

    def test_inventory_schema_references_all_materialized_tool_schemas(self):
        inventory = json.loads(
            (ROOT / "examples/mcp/eis-tian-readonly-mcp-tool-inventory.example.json").read_text(encoding="utf-8")
        )
        inventory_schema = json.loads(
            (ROOT / "schema/mcp/eis-tian-readonly-mcp-tool-inventory.schema.json").read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(inventory_schema)
        validate(instance=inventory, schema=inventory_schema)
        self.assertEqual({item["name"] for item in inventory["tools"]}, set(TOOLS))
        for item in inventory["tools"]:
            for ref_field in ("input_schema_ref", "output_schema_ref"):
                schema_path = ROOT / item[ref_field]
                self.assertTrue(schema_path.is_file(), str(schema_path))
                tool_schema = json.loads(schema_path.read_text(encoding="utf-8"))
                Draft202012Validator.check_schema(tool_schema)
        source_input = json.loads(
            (ROOT / "schema/mcp/tools/eis_tian_get_source_document.input.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(set(source_input["properties"]["source_id"]["enum"]), SOURCE_IDS)

    def test_server_has_no_mutation_or_arbitrary_fetch_tools(self):
        forbidden = {"write_file", "update_repository", "submit_result", "accept_result", "fetch_url", "run_shell"}
        self.assertFalse(forbidden.intersection(TOOLS))
        self.assertEqual(len(TOOLS), 6)


if __name__ == "__main__":
    unittest.main()
