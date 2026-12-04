#!/usr/bin/env python3
"""Contract-directed tests for the independent EIS-FCL-FPL-001 reference."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from verification.eis_fcl_fpl_001.interference_reference import (  # noqa: E402
    ATOL,
    RTOL,
    compare,
    decomposed_intensity,
    direct_intensity,
)
from verification.eis_fcl_fpl_001.run_reference import (  # noqa: E402
    EDGE_CASES,
    SAMPLE_COUNT,
    SEED,
    SplitMix64,
    randomized_cases,
)


class InterferenceReferenceTests(unittest.TestCase):
    def test_contract_edge_cases(self) -> None:
        for name, a, b in EDGE_CASES:
            with self.subTest(case=name):
                result = compare(a, b)
                self.assertTrue(
                    result.passed,
                    msg=(
                        f"{name}: direct={result.y_direct!r}, "
                        f"decomposed={result.y_decomposed!r}, "
                        f"error={result.absolute_error!r}, "
                        f"limit={result.tolerance_limit!r}"
                    ),
                )

    def test_fixed_randomized_domain(self) -> None:
        self.assertEqual(SAMPLE_COUNT, 10_000)
        failures = []
        for index, (a, b) in enumerate(randomized_cases()):
            result = compare(a, b)
            if not result.passed:
                failures.append(
                    (index, a, b, result.absolute_error, result.tolerance_limit)
                )
                if len(failures) == 5:
                    break
        self.assertFalse(failures, msg=f"randomized failures: {failures!r}")

    def test_generator_is_reproducible(self) -> None:
        left = SplitMix64(SEED)
        right = SplitMix64(SEED)
        self.assertEqual([left.next_u64() for _ in range(32)],
                         [right.next_u64() for _ in range(32)])

    def test_generator_values_stay_in_domain(self) -> None:
        for a, b in randomized_cases():
            for component in (a.real, a.imag, b.real, b.imag):
                self.assertTrue(math.isfinite(component))
                self.assertLessEqual(abs(component), 1.0e6)

    def test_zero_reference_has_no_relative_error(self) -> None:
        result = compare(0j, 0j)
        self.assertEqual(result.y_direct, 0.0)
        self.assertIsNone(result.relative_error)
        self.assertLessEqual(result.absolute_error, ATOL + RTOL * 0.0)

    def test_direct_and_decomposed_routes_are_separately_callable(self) -> None:
        a, b = 1.25 - 0.5j, -0.75 + 2.0j
        self.assertEqual(direct_intensity(a, b), compare(a, b).y_direct)
        self.assertEqual(decomposed_intensity(a, b), compare(a, b).y_decomposed)

    def test_cross_term_argument_exchange_symmetry(self) -> None:
        # Reversal of the two field arguments preserves Re(a * conjugate(b)).
        vectors = (
            (1.25 - 0.5j, -0.75 + 2.0j),
            (1.0 + 0.0j, 0.0 + 1.0j),
            (887658.9453450057 - 436685.54799366824j,
             -892413.5405573774 + 439983.66367990547j),
        )
        for a, b in vectors:
            with self.subTest(a=a, b=b):
                self.assertEqual(
                    decomposed_intensity(a, b),
                    decomposed_intensity(b, a),
                )

    def test_rejects_non_complex_inputs(self) -> None:
        with self.assertRaises(TypeError):
            direct_intensity(1.0, 0j)  # type: ignore[arg-type]

    def test_rejects_non_finite_components(self) -> None:
        for bad in (complex(float("nan"), 0.0),
                    complex(0.0, float("inf")),
                    complex(float("-inf"), 0.0)):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    compare(bad, 0j)

    def test_rejects_components_outside_domain(self) -> None:
        with self.assertRaises(ValueError):
            compare(complex(1_000_000.0001, 0.0), 0j)
        with self.assertRaises(ValueError):
            compare(0j, complex(0.0, -1_000_000.0001))


if __name__ == "__main__":
    unittest.main(verbosity=2)
