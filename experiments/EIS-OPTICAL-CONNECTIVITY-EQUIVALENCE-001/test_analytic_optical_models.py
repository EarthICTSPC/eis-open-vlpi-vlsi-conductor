"""F1 deterministic tests for synthetic ASSUMED optical models."""
import math
import unittest

from analytic_optical_models import (
    compose_ideal_mzi,
    ideal_combiner_2x2,
    ideal_splitter_1x2,
    phase_shifter_transfer,
    power,
    waveguide_transfer,
)


class TestSyntheticOpticalModels(unittest.TestCase):
    def test_lossless_waveguide_preserves_power_and_accumulates_phase(self):
        beta, length = 0.23, 12.0
        transfer = waveguide_transfer(beta, length)
        self.assertAlmostEqual(power(transfer), 1.0, places=12)
        self.assertAlmostEqual(abs(transfer), 1.0, places=12)
        self.assertAlmostEqual(math.atan2(transfer.imag, transfer.real), beta * length)

    def test_waveguide_power_loss_convention(self):
        alpha, length = 0.04, 10.0
        transfer = waveguide_transfer(0.0, length, alpha)
        self.assertAlmostEqual(power(transfer), math.exp(-alpha * length), places=12)

    def test_negative_waveguide_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            waveguide_transfer(1.0, -1.0)
        with self.assertRaises(ValueError):
            waveguide_transfer(1.0, 1.0, -0.1)

    def test_phase_shifter_phase_and_insertion_loss(self):
        phase, loss_db = 0.7, 3.0
        transfer = phase_shifter_transfer(phase, loss_db)
        self.assertAlmostEqual(math.atan2(transfer.imag, transfer.real), phase)
        self.assertAlmostEqual(power(transfer), 10.0 ** (-loss_db / 10.0), places=12)

    def test_splitter_is_equal_power_with_declared_relative_phase(self):
        upper, lower = ideal_splitter_1x2()
        self.assertAlmostEqual(power(upper), 0.5, places=12)
        self.assertAlmostEqual(power(lower), 0.5, places=12)
        self.assertAlmostEqual((lower / upper).real, 0.0, places=12)
        self.assertAlmostEqual((lower / upper).imag, 1.0, places=12)

    def test_combiner_is_unitary_for_arbitrary_inputs(self):
        upper, lower = 0.3 + 0.4j, -0.2 + 0.7j
        out1, out2 = ideal_combiner_2x2(upper, lower)
        self.assertAlmostEqual(power(out1) + power(out2), power(upper) + power(lower), places=12)

    def test_mzi_equal_arm_phase_routes_to_output_2(self):
        out1, out2 = compose_ideal_mzi()
        self.assertAlmostEqual(power(out1), 0.0, places=12)
        self.assertAlmostEqual(power(out2), 1.0, places=12)

    def test_mzi_pi_differential_phase_routes_to_output_1(self):
        out1, out2 = compose_ideal_mzi(upper_transfer=1.0, lower_transfer=-1.0)
        self.assertAlmostEqual(power(out1), 1.0, places=12)
        self.assertAlmostEqual(power(out2), 0.0, places=12)

    def test_mzi_power_accounting_with_arm_loss(self):
        upper = waveguide_transfer(0.0, 5.0, 0.02)
        lower = waveguide_transfer(0.0, 5.0, 0.02)
        out1, out2 = compose_ideal_mzi(upper, lower)
        self.assertLessEqual(power(out1) + power(out2), 1.0 + 1e-12)
        self.assertAlmostEqual(power(out1) + power(out2), math.exp(-0.1), places=12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
