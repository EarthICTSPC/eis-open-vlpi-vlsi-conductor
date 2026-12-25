#!/usr/bin/env python3
"""EIS-VLPI-FEASIBLE-VOLUME-SWEEP-001 v0.3.1.

Reproducible executable form of the supplied v0.3.0 equations.
This is a bounded scenario model, not a measured chip model.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Optional, Tuple
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys


@dataclass(frozen=True)
class ClaimGuard:
    metric: str
    value: float
    unit: str
    evidence_class: str
    source_pin: str


HIGH_BAND = {
    "efficiency_tops_per_w": 100.0,
    "energy_fj_per_op": 50.0,
}


def assert_no_claim_drift(claims: list[ClaimGuard]) -> None:
    allowed = {"measured_proto", "projected_optical_only", "mixed_mock", "unpinned"}
    for claim in claims:
        if claim.evidence_class not in allowed:
            raise ValueError(f"Unknown evidence class: {claim.evidence_class}")
        if not claim.source_pin.strip():
            raise ValueError(f"Claim without source_pin: {claim}")
        band = HIGH_BAND.get(claim.metric)
        if band is not None and claim.evidence_class == "measured_proto":
            drift = (
                claim.metric == "efficiency_tops_per_w" and claim.value >= band
            ) or (
                claim.metric == "energy_fj_per_op" and claim.value <= band
            )
            if drift:
                raise ValueError(
                    f"Claim drift blocked: {claim.metric}={claim.value} {claim.unit} "
                    f"marked measured_proto at {claim.source_pin}"
                )


@dataclass(frozen=True)
class Params:
    # System envelope: illustrative placeholders, not package-qualified limits.
    p_cap_w: float = 10.0
    a_cap_mm2: float = 100.0
    p_base_w: float = 2.0
    a_base_mm2: float = 30.0

    # O/E boundary per channel; source values/conditions require ledger review.
    p_adc_w: float = 0.0148
    a_adc_mm2: float = 0.00285
    p_tia_w: float = 0.003
    a_tia_mm2: float = 0.00005
    p_dac_w: float = 0.050
    a_dac_mm2: float = 0.011

    # KKA terms. lock-loop must be explicitly supplied; never silently zero.
    p_kka_static_hold_w: float = 0.055
    p_kka_lock_loop_w: Optional[float] = None
    p_kka_cal_per_ch_w: float = 0.03138
    a_kka_cell_mm2: float = 0.0001
    n_mzi_per_array: int = 11

    n_ch_max_kka: int = 16
    n_ch_max_oe: int = 64
    alpha_remod_axis: Tuple[float, ...] = (1.0, 0.0)

    h_grid: Tuple[int, ...] = (1, 2, 4, 8)
    l_grid: Tuple[int, ...] = (1, 2, 4, 8, 12)
    lam_grid: Tuple[int, ...] = (1, 2, 4, 8, 16, 32)
    mu_grid: Tuple[int, ...] = (1, 2, 4)


def kka_power(p: Params, n_arrays: int, channels: int, charge_cal: bool) -> float:
    if p.p_kka_lock_loop_w is None:
        raise ValueError("p_kka_lock_loop_w must be populated before KKA sweep")
    total = n_arrays * (p.p_kka_static_hold_w + p.p_kka_lock_loop_w)
    if charge_cal:
        total += n_arrays * channels * p.p_kka_cal_per_ch_w
    return total


def oe_power(p: Params, n_arrays: int, channels: int, alpha_remod: float) -> float:
    per_channel = p.p_adc_w + p.p_tia_w + alpha_remod * p.p_dac_w
    return p.p_base_w + n_arrays * channels * per_channel


def feasible(model: str, h: int, l: int, lam: int, mu: int,
             alpha_remod: float, charge_cal: bool, p: Params) -> tuple[bool, str]:
    n_arrays = h * l
    channels = lam * mu

    if model == "OE":
        power = oe_power(p, n_arrays, channels, alpha_remod)
        area = p.a_base_mm2 + n_arrays * channels * (
            p.a_adc_mm2 + p.a_tia_mm2 + alpha_remod * p.a_dac_mm2
        )
        channel_limit = p.n_ch_max_oe
    elif model == "KKA":
        power = kka_power(p, n_arrays, channels, charge_cal)
        area = p.a_base_mm2 + n_arrays * p.n_mzi_per_array * p.a_kka_cell_mm2
        channel_limit = p.n_ch_max_kka
    else:
        raise ValueError(f"Unknown model: {model}")

    if channels > channel_limit:
        return False, "channel_ceiling"
    if power > p.p_cap_w:
        return False, "power"
    if area > p.a_cap_mm2:
        return False, "area"
    return True, "ok"


def sweep(model: str, p: Params, alpha_remod: float, charge_cal: bool) -> dict:
    volume = 0
    feasible_points = 0
    rejection_reasons: dict[str, int] = {}
    for h in p.h_grid:
        for l in p.l_grid:
            for lam in p.lam_grid:
                for mu in p.mu_grid:
                    ok, reason = feasible(model, h, l, lam, mu, alpha_remod, charge_cal, p)
                    if ok:
                        feasible_points += 1
                        volume += h * lam * mu
                    else:
                        rejection_reasons[reason] = rejection_reasons.get(reason, 0) + 1
    return {
        "model": model,
        "alpha_remod": alpha_remod,
        "charge_cal_per_ch": charge_cal,
        "feasible_points": feasible_points,
        "feasible_volume": volume,
        "rejection_reasons": rejection_reasons,
    }


def run_matrix(p: Params, claims: list[ClaimGuard]) -> dict:
    assert_no_claim_drift(claims)
    rows = []
    for alpha in p.alpha_remod_axis:
        for charge in (False, True):
            oe = sweep("OE", p, alpha, charge)
            kka = sweep("KKA", p, alpha, charge)
            ratio = kka["feasible_volume"] / oe["feasible_volume"] if oe["feasible_volume"] else None
            rows.append({
                "alpha_remod": alpha,
                "charge_cal_per_ch": charge,
                "OE": oe,
                "KKA": kka,
                "KKA_to_OE_feasible_volume_ratio": ratio,
            })

    deltas = []
    for alpha in p.alpha_remod_axis:
        no_cal = next(r for r in rows if r["alpha_remod"] == alpha and not r["charge_cal_per_ch"])
        with_cal = next(r for r in rows if r["alpha_remod"] == alpha and r["charge_cal_per_ch"])
        deltas.append({
            "alpha_remod": alpha,
            "delta_kka_feasible_volume_with_minus_without_cal": (
                with_cal["KKA"]["feasible_volume"] - no_cal["KKA"]["feasible_volume"]
            ),
            "delta_ratio_with_minus_without_cal": (
                with_cal["KKA_to_OE_feasible_volume_ratio"]
                - no_cal["KKA_to_OE_feasible_volume_ratio"]
            ),
        })
    return {"rows": rows, "deltas": deltas}


def canonical_sha256(value: object) -> str:
    blob = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(blob).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kka-lock-loop-w", type=float, required=True,
                        help="Explicit scenario input; 0.0 is a placeholder, not a measured value.")
    parser.add_argument("--output", default="sweep-sidecar.json")
    parser.add_argument("--lock-loop-evidence", default="ASSUMPTION_PLACEHOLDER")
    args = parser.parse_args()

    p = Params(p_kka_lock_loop_w=args.kka_lock_loop_w)
    claims: list[ClaimGuard] = []
    result = run_matrix(p, claims)
    params_dict = asdict(p)
    claims_dict = [asdict(c) for c in claims]
    sidecar = {
        "artifact": "EIS-VLPI-FEASIBLE-VOLUME-SWEEP-001",
        "version": "0.3.1",
        "execution_status": "EXECUTED_SCENARIO_MODEL",
        "evidence_class": "SIMULATED_MODEL_OUTPUT",
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "parameters": params_dict,
        "params_sha256": canonical_sha256(params_dict),
        "claims": claims_dict,
        "claims_sha256": canonical_sha256(claims_dict),
        "claim_guard_passed": True,
        "lock_loop_evidence_label": args.lock_loop_evidence,
        "model_scope_warnings": [
            "SoftMax share is not modeled in these equations.",
            "The supplied softmax_share_range does not change sweep outputs.",
            "MDM crosstalk/loss is not modeled in these equations.",
            "The OE/KKA equations are a simplified boundary-cost scenario model, not a complete workload or chip power model.",
            "A zero lock-loop input is an explicit sensitivity placeholder, not a source-reported measurement.",
            "No PDK area extraction, thermal model, optical loss budget, or workload accuracy constraint is included."
        ],
        **result,
    }
    Path(args.output).write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": args.output, "params_sha256": sidecar["params_sha256"],
                      "claims_sha256": sidecar["claims_sha256"],
                      "rows": len(result["rows"]), "deltas": result["deltas"]}, indent=2))


if __name__ == "__main__":
    main()
