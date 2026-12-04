"""G4 independent known-answer, edge, conservation, and deterministic tests."""
from __future__ import annotations

import math
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from eis_tian_pic_interface import ATOL, RTOL, evaluate, transform  # noqa: E402


def assert_close(test: unittest.TestCase, actual: float, expected: float) -> None:
    test.assertLessEqual(abs(actual - expected), ATOL + RTOL * abs(expected))


class TianPicInterfaceTests(unittest.TestCase):
    def test_known_answer_phase_zero(self):
        result = evaluate(1 + 0j, 1 + 0j)
        assert_close(self, result["P_S"], 2.0)
        assert_close(self, result["P_M"], 0.0)
        assert_close(self, result["DELTA_P"], 2.0)

    def test_known_answer_quadrature(self):
        result = evaluate(1 + 0j, 0 + 1j)
        assert_close(self, result["P_S"], 1.0)
        assert_close(self, result["P_M"], 1.0)
        assert_close(self, result["DELTA_P"], 0.0)

    def test_known_answer_phase_pi(self):
        result = evaluate(1 + 0j, -1 + 0j)
        assert_close(self, result["P_S"], 0.0)
        assert_close(self, result["P_M"], 2.0)
        assert_close(self, result["DELTA_P"], -2.0)

    def test_zero_and_single_input_edges(self):
        for a, b in ((0j, 0j), (1.25 - 2.5j, 0j), (0j, -3 + 0.5j)):
            result = evaluate(a, b)
            assert_close(self, result["TOTAL"], abs(a) ** 2 + abs(b) ** 2)
            assert_close(self, result["DELTA_P"], 2.0 * (a * b.conjugate()).real)

    def test_equal_and_opposite_fields(self):
        a = 0.375 - 0.625j
        same = evaluate(a, a)
        opposite = evaluate(a, -a)
        assert_close(self, same["P_M"], 0.0)
        assert_close(self, same["P_S"], 2.0 * abs(a) ** 2)
        assert_close(self, opposite["P_S"], 0.0)
        assert_close(self, opposite["P_M"], 2.0 * abs(a) ** 2)

    def test_reference_matrix_is_unitary(self):
        q = 1.0 / math.sqrt(2.0)
        matrix = ((q + 0j, q + 0j), (q + 0j, -q + 0j))
        for column in range(2):
            norm = sum(abs(matrix[row][column]) ** 2 for row in range(2))
            assert_close(self, norm, 1.0)
        inner = sum(matrix[row][0].conjugate() * matrix[row][1] for row in range(2))
        assert_close(self, abs(inner), 0.0)

        # Basis-vector action checks the declared [A,B] -> [S,M] order.
        self.assertEqual(transform(1 + 0j, 0j), (q + 0j, q + 0j))
        self.assertEqual(transform(0j, 1 + 0j), (q + 0j, -q + 0j))

    def test_deterministic_random_identity_regression(self):
        rng = random.Random(0xE15_2026)
        for _ in range(10_000):
            a = complex(rng.uniform(-1000, 1000), rng.uniform(-1000, 1000))
            b = complex(rng.uniform(-1000, 1000), rng.uniform(-1000, 1000))
            result = evaluate(a, b)
            expected_cross = 2.0 * (a * b.conjugate()).real
            expected_total = abs(a) ** 2 + abs(b) ** 2
            assert_close(self, result["DELTA_P"], expected_cross)
            assert_close(self, result["TOTAL"], expected_total)

    def test_numeric_domain_rejects_nonfinite_and_out_of_range(self):
        invalid = (complex(float("nan"), 0), complex(0, float("inf")),
                   complex(1_000_000.1, 0), complex(0, -1_000_000.1))
        for value in invalid:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    transform(value, 0j)

    def test_numeric_domain_accepts_boundary(self):
        result = evaluate(complex(1_000_000, -1_000_000), 0j)
        self.assertTrue(math.isfinite(result["TOTAL"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
