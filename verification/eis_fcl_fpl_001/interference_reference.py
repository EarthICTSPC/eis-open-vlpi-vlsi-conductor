"""Independent binary64 reference for EIS-FCL-FPL-001.

The direct and decomposed routes are separate evaluations of the frozen
identity. Dekker two-product residuals and math.fsum compensate for avoidable
rounding loss in the finite, bounded input domain; no tolerance is relaxed.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

MAX_COMPONENT = 1.0e6
ATOL = 1.0e-12
RTOL = 1.0e-12
_DEKKER_SPLITTER = 134217729.0  # 2**27 + 1, for IEEE-754 binary64.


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


def _two_product(left: float, right: float, name: str) -> tuple[float, float]:
    """Return rounded product and Dekker residual for finite bounded operands."""
    product = _require_finite(left * right, f"{name} product")
    left_split = _DEKKER_SPLITTER * left
    left_high = left_split - (left_split - left)
    left_low = left - left_high
    right_split = _DEKKER_SPLITTER * right
    right_high = right_split - (right_split - right)
    right_low = right - right_high
    residual = (
        ((left_high * right_high - product)
         + left_high * right_low
         + left_low * right_high)
        + left_low * right_low
    )
    return product, _require_finite(residual, f"{name} product residual")


def direct_intensity(a: complex, b: complex) -> float:
    """Compute |a+b|^2 from the combined field (direct route)."""
    _validate_field(a, "a")
    _validate_field(b, "b")

    sum_real = _require_finite(a.real + b.real, "combined real component")
    sum_imag = _require_finite(a.imag + b.imag, "combined imaginary component")
    real_product, real_residual = _two_product(
        sum_real, sum_real, "combined real square"
    )
    imag_product, imag_residual = _two_product(
        sum_imag, sum_imag, "combined imaginary square"
    )
    return _require_finite(
        math.fsum((real_product, real_residual, imag_product, imag_residual)),
        "direct intensity",
    )


def decomposed_intensity(a: complex, b: complex) -> float:
    """Compute |a|^2 + |b|^2 + 2 Re(a conjugate(b)) independently."""
    _validate_field(a, "a")
    _validate_field(b, "b")

    # The six products are evaluated from the decomposition, not from a+b.
    products = (
        _two_product(a.real, a.real, "a real square"),
        _two_product(a.imag, a.imag, "a imaginary square"),
        _two_product(b.real, b.real, "b real square"),
        _two_product(b.imag, b.imag, "b imaginary square"),
        _two_product(a.real, b.real, "cross-term real product"),
        _two_product(a.imag, b.imag, "cross-term imaginary product"),
    )
    # Re(a * conjugate(b)) = a.real*b.real + a.imag*b.imag.
    # Apply the factor two to both each rounded product and its residual.
    terms = []
    for index, (product, residual) in enumerate(products):
        factor = 2.0 if index >= 4 else 1.0
        terms.extend((factor * product, factor * residual))
    return _require_finite(math.fsum(terms), "decomposed intensity")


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
