"""Deterministic reference tests for EIS-KKA-CODESIGN-EVALUATOR-001 v0.2.

Run from this directory:
    python -m unittest -v
Uses only the Python standard library. This validates the abstract reference
transaction; it does not model or qualify physical PIC behavior.
"""
import copy
import json
import math
import unittest
from jsonschema import Draft202012Validator
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIXTURE = ROOT / "interface-transaction-known-answer.json"
SCHEMA = ROOT / "interface-transaction.schema.json"
PARAMETER_SCHEMA = ROOT / "parameter-state.schema.json"
RESULT_SCHEMA = ROOT / "interface-transaction-result.schema.json"


class TransactionError(ValueError):
    pass


def _complex(value):
    return complex(float(value["re"]), float(value["im"]))


def validate_parameter_read(state, compute_time_ns):
    if state["programming_status"] == "invalid":
        raise TransactionError("parameter version is invalid")
    if state["settling_complete_time_ns"] < state["commit_time_ns"]:
        raise TransactionError("settling completion precedes commit")
    if state["valid_from_ns"] < state["settling_complete_time_ns"]:
        raise TransactionError("validity begins before settling completes")
    if state["valid_until_ns"] < state["valid_from_ns"]:
        raise TransactionError("validity interval is reversed")
    if state["programming_status"] != "committed":
        raise TransactionError("parameter version is not committed")
    if compute_time_ns < state["commit_time_ns"]:
        raise TransactionError("read occurs before commit")
    if compute_time_ns < state["settling_complete_time_ns"]:
        raise TransactionError("read occurs before settling completes")
    if not (state["valid_from_ns"] <= compute_time_ns <= state["valid_until_ns"]):
        raise TransactionError("parameter version is outside its validity interval")
    if state["calibration_required"] and state["calibration_status"] != "passed":
        raise TransactionError("required calibration has not passed")
    if not state["calibration_required"] and state["calibration_status"] not in ("not_required", "passed"):
        raise TransactionError("inconsistent calibration status")


def execute_transaction(transaction):
    state = transaction["parameter_state"]
    validate_parameter_read(state, transaction["compute_time_ns"])

    if transaction["operation"] != "logical_two_input_interference_v1":
        raise TransactionError("unsupported operation")
    if transaction["detector_convention"] != "differential_power_ps_minus_pm":
        raise TransactionError("unsupported detector convention")

    a = _complex(transaction["inputs"]["A"])
    b = _complex(transaction["inputs"]["B"])
    scale = math.sqrt(0.5)
    s = (a + b) * scale
    m = (a - b) * scale
    p_s = abs(s) ** 2
    p_m = abs(m) ** 2
    return {
        "P_S": p_s,
        "P_M": p_m,
        "differential": p_s - p_m,
        "parameter_version_id": state["parameter_version_id"],
        "status": "REFERENCE_PASS",
        "transaction_id": transaction["transaction_id"],
        "latency_ns": None,
        "energy_j": None,
        "energy_status": "UNKNOWN",
        "provenance": ["SOURCE_DERIVED", "NUMERICALLY_TESTED", "ASSUMED"]
    }


def load_fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class ReferenceTransactionTests(unittest.TestCase):
    def test_fixture_and_schemas_are_valid_json(self):
        tx = load_fixture()
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        parameter_schema = json.loads(PARAMETER_SCHEMA.read_text(encoding="utf-8"))
        result_schema = json.loads(RESULT_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(parameter_schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(tx["operation"], "logical_two_input_interference_v1")
        Draft202012Validator.check_schema(schema)
        Draft202012Validator.check_schema(parameter_schema)
        Draft202012Validator.check_schema(result_schema)
        Draft202012Validator(schema).validate(tx)
        Draft202012Validator(parameter_schema).validate(tx["parameter_state"])

    def test_known_answer_balanced_phase(self):
        result = execute_transaction(load_fixture())
        self.assertAlmostEqual(result["P_S"], 1.0, places=14)
        self.assertAlmostEqual(result["P_M"], 1.0, places=14)
        self.assertAlmostEqual(result["differential"], 0.0, places=14)
        self.assertEqual(result["status"], "REFERENCE_PASS")
        result_schema = json.loads(RESULT_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator(result_schema).validate(result)
        self.assertIsNone(result["latency_ns"])
        self.assertIsNone(result["energy_j"])
        self.assertEqual(result["energy_status"], "UNKNOWN")

    def test_reject_before_commit(self):
        tx = load_fixture()
        tx["compute_time_ns"] = 9
        with self.assertRaisesRegex(TransactionError, "before commit"):
            execute_transaction(tx)

    def test_reject_before_settling(self):
        tx = load_fixture()
        tx["compute_time_ns"] = 19
        with self.assertRaisesRegex(TransactionError, "before settling"):
            execute_transaction(tx)

    def test_reject_outside_validity_interval(self):
        tx = load_fixture()
        tx["compute_time_ns"] = 101
        with self.assertRaisesRegex(TransactionError, "validity interval"):
            execute_transaction(tx)

    def test_reject_when_required_calibration_has_not_passed(self):
        tx = load_fixture()
        tx["parameter_state"]["calibration_status"] = "pending"
        with self.assertRaisesRegex(TransactionError, "calibration"):
            execute_transaction(tx)

    def test_reject_inconsistent_lifecycle_timestamps(self):
        tx = load_fixture()
        tx["parameter_state"]["settling_complete_time_ns"] = 9
        with self.assertRaisesRegex(TransactionError, "precedes commit"):
            execute_transaction(tx)

    def test_reject_uncommitted_parameter_version(self):
        tx = load_fixture()
        tx["parameter_state"]["programming_status"] = "programmed"
        with self.assertRaisesRegex(TransactionError, "not committed"):
            execute_transaction(tx)

    def test_version_used_is_recorded(self):
        tx = load_fixture()
        result = execute_transaction(tx)
        self.assertEqual(result["parameter_version_id"], "KKA-REF-STATE-0001")


if __name__ == "__main__":
    unittest.main()
