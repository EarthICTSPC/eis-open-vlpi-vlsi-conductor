"""Numerical reference for the frozen EIS Tian PIC single-channel interface."""
from __future__ import annotations

import math

MAX_ABS_COMPONENT = 1_000_000.0
ATOL = 1e-12
RTOL = 1e-12


def _field(value: complex) -> complex:
    z = complex(value)
    if not (math.isfinite(z.real) and math.isfinite(z.imag)):
        raise ValueError("field components must be finite")
    if abs(z.real) > MAX_ABS_COMPONENT or abs(z.imag) > MAX_ABS_COMPONENT:
        raise ValueError("field component exceeds the frozen numeric domain")
    return z


def transform(a: complex, b: complex) -> tuple[complex, complex]:
    """Apply the logical ideal reference transform; not a physical MMI model."""
    a = _field(a)
    b = _field(b)
    scale = math.sqrt(2.0)
    return (a + b) / scale, (a - b) / scale


def evaluate(a: complex, b: complex) -> dict[str, complex | float]:
    """Return logical output fields, powers, differential, and total power."""
    s, m = transform(a, b)
    p_s = abs(s) ** 2
    p_m = abs(m) ** 2
    return {
        "S": s,
        "M": m,
        "P_S": p_s,
        "P_M": p_m,
        "DELTA_P": p_s - p_m,
        "TOTAL": p_s + p_m,
    }
