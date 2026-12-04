"""Independent binary64 reference for EIS-FCL-FPL-001.

This module deliberately contains no Lean bindings and no third-party runtime
dependencies. The direct and decomposed paths are separately expressed.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

MAX_COMPONENT = 1.0e6
ATOL = 1.0e-12
RTOL = 1.0e-12


@dataclass(frozen=True)
class Comparison:
    y_direct: float
    y_decomposed: float
    absolute_error: float
    relative_error: float | None
    tolerance_limit: float
    passed: bool


def _validate_field(value: complex, name: str) -> None:
    """Enforce the frozen finite binary64 complex-component domain."""
    if not isinstance(value, complex):
        raise TypeError(f"{name} must be a Python complex value")
    real = value.real
    imag = value.imag
    if not math.isfinite(real) or not math.isfinite(imag):
        raise ValueError(f"{name} components must be finite")
    if abs(real) > MAX_COMPONENT or abs(imag) > MAX_COMPONENT:
        raise ValueError(
            f"{name} components must each have absolute value <= {MAX_COMPONENT:g}"
        )


def _require_finite(value: float, name: str) -> float:
    if not math.isfinite(value):
        raise ArithmeticError(f"{name} is not finite")
    return value


def direct_intensity(a: complex, b: complex) -> float:
    """Compute |a+b|^2 from the combined field (direct route)."""
    _validate_field(a, "a")
    _validate_field(b, "b")

    sum_real = _require_finite(a.real + b.real, "combined real component")
    sum_imag = _require_finite(a.imag + b.imag, "combined imaginary component")
    real_square = _require_finite(sum_real * sum_real, "combined real square")
    imag_square = _require_finite(sum_imag * sum_imag, "combined imaginary square")
    return _require_finite(real_square + imag_square, "direct intensity")


def decomposed_intensity(a: complex, b: complex) -> float:
    """Compute |a|^2 + |b|^2 + 2 Re(a conjugate(b)) independently."""
    _validate_field(a, "a")
    _validate_field(b, "b")

    a_real_square = _require_finite(a.real * a.real, "a real square")
    a_imag_square = _require_finite(a.imag * a.imag, "a imaginary square")
    b_real_square = _require_finite(b.real * b.real, "b real square")
    b_imag_square = _require_finite(b.imag * b.imag, "b imaginary square")

    a_intensity = _require_finite(
        a_real_square + a_imag_square, "a squared magnitude"
    )
    b_intensity = _require_finite(
        b_real_square + b_imag_square, "b squared magnitude"
    )

    # Re(a * conjugate(b)) = a.real*b.real + a.imag*b.imag.
    cross_real = _require_finite(a.real * b.real, "cross-term real product")
    cross_imag = _require_finite(a.imag * b.imag, "cross-term imaginary product")
    cross_term = _require_finite(cross_real + cross_imag, "cross-term")
    doubled_cross_term = _require_finite(2.0 * cross_term, "doubled cross-term")

    partial = _require_finite(a_intensity + b_intensity, "intensity partial sum")
    return _require_finite(
        partial + doubled_cross_term, "decomposed intensity"
    )


def compare(a: complex, b: complex) -> Comparison:
    """Evaluate both routes and apply the frozen absolute/relative criterion."""
    y_direct = direct_intensity(a, b)
    y_decomposed = decomposed_intensity(a, b)
    absolute_error = _require_finite(
        abs(y_direct - y_decomposed), "absolute error"
    )
    relative_error = (
        None
        if y_direct == 0.0
        else _require_finite(absolute_error / abs(y_direct), "relative error")
    )
    tolerance_limit = _require_finite(
        ATOL + RTOL * abs(y_direct), "acceptance tolerance"
    )
    return Comparison(
        y_direct=y_direct,
        y_decomposed=y_decomposed,
        absolute_error=absolute_error,
        relative_error=relative_error,
        tolerance_limit=tolerance_limit,
        passed=absolute_error <= tolerance_limit,
    )
