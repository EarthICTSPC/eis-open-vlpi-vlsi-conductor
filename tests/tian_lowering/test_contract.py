from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "tian_lowering"))
from validate_contract import evaluate  # noqa: E402
from resolve_soi_overlay import evaluate as evaluate_overlay  # noqa: E402


class TianLoweringContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "experiments/EIS-TIAN-CONDUCTOR-LOWERING-001/contract.json"
        cls.contract = json.loads(path.read_text(encoding="utf-8"))
        overlay_path = ROOT / "experiments/EIS-TIAN-CONDUCTOR-LOWERING-001/soi_technology_overlay.json"
        cls.overlay = json.loads(overlay_path.read_text(encoding="utf-8"))

    def test_source_reported_architecture_arithmetic(self):
        result = evaluate(self.contract)
        arch = result["source_reported_architecture"]
        self.assertEqual(arch["total_mzis"], 11)
        self.assertEqual(arch["total_phase_shifter_controls"], 33)
        self.assertEqual(result["derived_values"]["documented_internal_mmi_instances"]["value"], 22)

    def test_unknown_physical_inputs_remain_unknown(self):
        result = evaluate(self.contract)
        self.assertGreater(result["unresolved_input_count"], 0)
        self.assertIn("operating_wavelength_um", result["unresolved_inputs"])
        self.assertIn("buried_oxide_thickness_and_material_model", result["unresolved_inputs"])
        self.assertIn("mmi_geometry_and_port_coordinates", result["unresolved_inputs"])

    def test_no_cloud_or_paid_simulation_authorized(self):
        result = evaluate(self.contract)
        self.assertFalse(result["simulation_submitted"])
        self.assertEqual(result["cloud_calls"], 0)
        self.assertEqual(result["flexcompute_credits_spent"], 0)
        self.assertFalse(self.contract["execution_policy"]["cloud_submission_authorized"])

    def test_no_implicit_defaults(self):
        result = evaluate(self.contract)
        self.assertFalse(self.contract["execution_policy"]["implicit_material_defaults"])
        self.assertFalse(self.contract["execution_policy"]["unknown_parameter_substitution"])

    def test_waveguide_lowering_is_blocked_until_stack_is_complete(self):
        result = evaluate(self.contract)
        stage = next(x for x in result["lowering_stages"] if x["stage_id"] == "L3")
        self.assertEqual(stage["status"], "BLOCKED_MISSING_INPUTS")
        self.assertIn("operating_wavelength_um", stage["missing_inputs"])

    def test_mmi_and_full_ptc_are_not_claimed(self):
        result = evaluate(self.contract)
        mmi = next(x for x in result["lowering_stages"] if x["stage_id"] == "L4")
        full = next(x for x in result["lowering_stages"] if x["stage_id"] == "L6")
        self.assertEqual(mmi["status"], "BLOCKED_MISSING_INPUTS")
        self.assertEqual(full["status"], "BLOCKED_MISSING_INPUTS")
        self.assertFalse(result["tapeout_ready"])

    def test_soi_overlay_template_is_blocked_without_invented_values(self):
        result = evaluate_overlay(self.overlay)
        self.assertEqual(result["status"], "BLOCKED_INCOMPLETE_PROVENANCE")
        self.assertEqual(result["required_field_count"], 8)
        self.assertEqual(len(result["missing_fields"]), 8)
        self.assertFalse(result["solver_model_generated"])
        self.assertEqual(result["flexcompute_credits_spent"], 0)

    def test_soi_overlay_rejects_values_without_provenance(self):
        candidate = json.loads(json.dumps(self.overlay))
        candidate["fields"]["operating_wavelength_um"] = {
            "value": 1.55, "evidence": "UNKNOWN", "source": None
        }
        result = evaluate_overlay(candidate)
        self.assertIn("operating_wavelength_um", result["invalid_provenance_fields"])
        self.assertEqual(result["status"], "BLOCKED_INCOMPLETE_PROVENANCE")


if __name__ == "__main__":
    unittest.main()
