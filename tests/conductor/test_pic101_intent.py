import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "conductor"))
from check_pic101_json_lean_consistency import validate_intent  # noqa: E402


class PIC101NegativeFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = ROOT / "research/architecture/fixtures/pic101-mzi-intent-001.json"
        cls.valid = json.loads(fixture.read_text(encoding="utf-8"))

    def mutated(self):
        return copy.deepcopy(self.valid)

    def assert_rejected_as(self, data, reason):
        self.assertIn(reason, validate_intent(data))

    def test_canonical_fixture_is_structurally_valid(self):
        self.assertEqual([], validate_intent(self.mutated()))

    def test_duplicate_port_id(self):
        data = self.mutated()
        data["ports"].append(copy.deepcopy(data["ports"][0]))
        self.assert_rejected_as(data, "DUPLICATE_PORT_ID")

    def test_orphan_port_owner(self):
        data = self.mutated()
        data["ports"].append({
            "id": "P_ORPHAN", "component": "C_GHOST",
            "direction": "OUT", "optical_type": "TE"
        })
        self.assert_rejected_as(data, "ORPHAN_PORT_OWNER")

    def test_missing_connection_endpoint(self):
        data = self.mutated()
        data["connections"][0]["to"] = "P_MISSING"
        self.assert_rejected_as(data, "MISSING_CONNECTION_ENDPOINT")

    def test_reversed_connection_direction(self):
        data = self.mutated()
        data["ports"][0]["direction"] = "IN"
        self.assert_rejected_as(data, "DIRECTION_MISMATCH")

    def test_incompatible_optical_type(self):
        data = self.mutated()
        data["ports"][1]["optical_type"] = "TM"
        self.assert_rejected_as(data, "OPTICAL_TYPE_MISMATCH")

    def test_same_component_connection(self):
        data = self.mutated()
        data["connections"].append({"from": "P_A_OUT", "to": "P_A_IN"})
        self.assert_rejected_as(data, "SAME_COMPONENT_CONNECTION")

    def test_disconnected_boundary(self):
        data = self.mutated()
        data["connections"] = [
            c for c in data["connections"] if c["from"] != "P_C_OUT"
        ]
        self.assert_rejected_as(data, "BOUNDARY_DISCONNECTED")

    def test_missing_second_arm_route(self):
        data = self.mutated()
        data["connections"] = [
            c for c in data["connections"]
            if c["from"] not in {"P_S_B", "P_B_OUT"}
        ]
        self.assert_rejected_as(data, "ARM_ROUTE_MISSING")

    def test_duplicate_arm_component_declaration(self):
        data = self.mutated()
        data["topology"]["arm_components"] = ["C_ARM_A", "C_ARM_A"]
        self.assert_rejected_as(data, "TWO_DISTINCT_ARMS_NOT_DECLARED")


if __name__ == "__main__":
    unittest.main()
