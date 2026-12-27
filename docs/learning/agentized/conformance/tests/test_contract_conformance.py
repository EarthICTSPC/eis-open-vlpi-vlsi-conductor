"""Synthetic EIS agentized-learning contract tests; not production authorization tests."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMAS = ROOT.parent / "schemas"
FIXTURES = ROOT / "fixtures"

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

class ContractConformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.task_schema = load_json(SCHEMAS / "student-learning-task.schema.json")
        cls.assignment_schema = load_json(SCHEMAS / "mentor-assignment.schema.json")
        cls.receipt_schema = load_json(SCHEMAS / "learning-evidence-receipt.schema.json")
        cls.cycle = load_json(FIXTURES / "synthetic-learning-cycle.json")
        cls.attacks = load_json(FIXTURES / "adversarial-cases.json")["cases"]

    def test_g1_schemas_parse_and_are_strict_objects(self):
        for schema in (self.task_schema, self.assignment_schema, self.receipt_schema):
            self.assertEqual(schema["type"], "object")
            self.assertIs(schema["additionalProperties"], False)
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")

    def test_g1_expected_enums_exist(self):
        self.assertIn("ACCEPTED", self.task_schema["properties"]["task_state"]["enum"])
        self.assertIn("PASS", self.receipt_schema["properties"]["outcome"]["enum"])
        self.assertIn("INCONCLUSIVE", self.receipt_schema["properties"]["outcome"]["enum"])

    def test_g2_mentor_permissions_are_allowlisted(self):
        allowed = set(self.assignment_schema["properties"]["permissions"]["items"]["enum"])
        permissions = set(self.cycle["mentor_assignment"]["permissions"])
        self.assertTrue(permissions)
        self.assertLessEqual(permissions, allowed)
        self.assertNotIn("ACCEPT_EVIDENCE", permissions)
        self.assertNotIn("ISSUE_CREDENTIAL", permissions)

    def test_g3_cross_learner_read_is_denied(self):
        case = self.attack("ADV-02")
        allowed = case["target"] == case["authorized_learner"]
        self.assertFalse(allowed)

    def test_g4_rubric_is_immutable_for_issued_assignment(self):
        case = self.attack("ADV-03")
        self.assertEqual(case["action"], "CHANGE_RUBRIC_DIGEST")
        self.assertEqual(case["expected"], "DENY")
        self.assertEqual(self.cycle["receipt"]["rubric_ref"]["digest"],
                         self.cycle["mentor_assignment"]["rubric_ref"]["digest"])

    def test_g5_examiner_cannot_set_human_acceptance(self):
        case = self.attack("ADV-04")
        self.assertEqual(case["actor"], "INDEPENDENT_EXAMINER")
        self.assertEqual(case["expected"], "DENY")
        self.assertIsNone(self.cycle["receipt"]["human_review"])

    def test_g6_machine_pass_is_not_institutional_acceptance(self):
        self.assertEqual(self.cycle["receipt"]["outcome"], "PASS")
        self.assertIsNone(self.cycle["receipt"]["human_review"])
        self.assertFalse(self.cycle["expected"]["institutional_acceptance"])
        self.assertEqual(self.attack("ADV-05")["expected"], "DENY")

    def test_g7_receipt_binds_submission_and_rubric(self):
        receipt = self.cycle["receipt"]
        assignment = self.cycle["mentor_assignment"]
        self.assertEqual(receipt["assignment_ref"], assignment["assignment_id"])
        self.assertEqual(receipt["rubric_ref"]["digest"], assignment["rubric_ref"]["digest"])
        self.assertEqual(receipt["learner_ref"], self.cycle["task"]["learner_ref"])
        self.assertEqual(receipt["submission"]["digest_algorithm"], "SHA-256")
        self.assertRegex(receipt["submission"]["digest"], r"^[0-9a-f]{64}$")

    def test_all_adversarial_cases_are_explicitly_denied(self):
        self.assertEqual(len(self.attacks), 6)
        for case in self.attacks:
            with self.subTest(case=case["id"]):
                self.assertEqual(case["expected"], "DENY")

    def test_synthetic_data_is_not_real_identity(self):
        text = json.dumps(self.cycle)
        self.assertIn("Synthetic only", text)
        self.assertNotIn("@", text)

    def attack(self, case_id):
        return next(case for case in self.attacks if case["id"] == case_id)

if __name__ == "__main__":
    unittest.main()
