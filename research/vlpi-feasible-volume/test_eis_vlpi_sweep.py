import unittest
from dataclasses import replace
from eis_vlpi_sweep import Params, ClaimGuard, assert_no_claim_drift, run_matrix, feasible

class SweepTests(unittest.TestCase):
    def test_missing_lock_loop_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "lock-loop"):
            run_matrix(Params(), [])

    def test_explicit_zero_is_sensitivity_input(self):
        result = run_matrix(Params(p_kka_lock_loop_w=0.0), [])
        self.assertEqual(len(result["rows"]), 4)
        self.assertEqual(len(result["deltas"]), 2)

    def test_calibration_charge_reduces_or_preserves_kka_feasible_volume(self):
        result = run_matrix(Params(p_kka_lock_loop_w=0.0), [])
        for delta in result["deltas"]:
            self.assertLessEqual(delta["delta_kka_feasible_volume_with_minus_without_cal"], 0)

    def test_empty_source_pin_rejected(self):
        claim = ClaimGuard("efficiency_tops_per_w", 7.0, "TOPS/W", "measured_proto", "")
        with self.assertRaisesRegex(ValueError, "source_pin"):
            assert_no_claim_drift([claim])

    def test_high_efficiency_claim_class_drift_rejected(self):
        claim = ClaimGuard("efficiency_tops_per_w", 500.0, "TOPS/W", "measured_proto", "Tian-2025")
        with self.assertRaisesRegex(ValueError, "Claim drift blocked"):
            assert_no_claim_drift([claim])

    def test_unknown_evidence_class_rejected(self):
        claim = ClaimGuard("accuracy", 94.0, "%", "marketing", "Tian-2025")
        with self.assertRaisesRegex(ValueError, "Unknown evidence class"):
            assert_no_claim_drift([claim])

    def test_invalid_model_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown model"):
            feasible("UNKNOWN", 1, 1, 1, 1, 1.0, False, Params(p_kka_lock_loop_w=0.0))

if __name__ == "__main__":
    unittest.main()
