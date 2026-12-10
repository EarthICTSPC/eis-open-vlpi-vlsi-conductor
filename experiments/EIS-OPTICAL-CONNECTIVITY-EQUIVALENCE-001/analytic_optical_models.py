"""Synthetic analytic optical fixtures for F1 model-contract testing.

All functions are idealized mathematical fixtures, not device models. Parameters
must be labeled ASSUMED unless replaced by source-backed or measured data.
"""
from __future__ import annotations

import cmath
import math


def waveguide_transfer(
    beta_rad_per_um: float,
    length_um: float,
    power_loss_np_per_um: float = 0.0,
) -> complex:
    """Complex propagation; power decays as exp(-power_loss_np_per_um * length)."""
    if length_um < 0 or power_loss_np_per_um < 0:
        raise ValueError("length and power-loss coefficient must be non-negative")
    return cmath.exp(
        1j * beta_rad_per_um * length_um
        - 0.5 * power_loss_np_per_um * length_um
    )


def phase_shifter_transfer(phase_rad: float, insertion_loss_db: float = 0.0) -> complex:
    """Single-mode phase shifter with power insertion loss specified in dB."""
    if insertion_loss_db < 0:
        raise ValueError("insertion_loss_db must be non-negative")
    amplitude = 10.0 ** (-insertion_loss_db / 20.0)
    return amplitude * cmath.exp(1j * phase_rad)


def ideal_splitter_1x2(input_amplitude: complex = 1.0) -> tuple[complex, complex]:
    """Synthetic lossless 50:50 splitter; outputs are (upper, lower)."""
    scale = 1.0 / math.sqrt(2.0)
    return input_amplitude * scale, 1j * input_amplitude * scale


def ideal_combiner_2x2(
    upper: complex,
    lower: complex,
) -> tuple[complex, complex]:
    """Synthetic unitary combiner S=1/sqrt(2)*[[1,i],[i,1]]."""
    scale = 1.0 / math.sqrt(2.0)
    return (
        scale * (upper + 1j * lower),
        scale * (1j * upper + lower),
    )


def compose_ideal_mzi(
    upper_transfer: complex = 1.0,
    lower_transfer: complex = 1.0,
    input_amplitude: complex = 1.0,
) -> tuple[complex, complex]:
    """Compose splitter, two arm transfers, and combiner in declared port order."""
    upper, lower = ideal_splitter_1x2(input_amplitude)
    return ideal_combiner_2x2(
        upper * upper_transfer,
        lower * lower_transfer,
    )


def power(amplitude: complex) -> float:
    return abs(amplitude) ** 2
