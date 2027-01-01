#!/usr/bin/env python3
"""Constrained and sensitivity sweep for the synthetic EIS Pareto alpha 0.042 fixture.

All values are pedagogical assumptions. No physical or real-PDK inference is valid.
Python standard library only.
"""
import csv, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
pdk = json.loads((ROOT / "mock_pdk_0.042.json").read_text())
lam = pdk["wavelength_m"]
space = pdk["design_space"]
constraints = pdk["synthetic_constraints"]
objectives = ["Ppi_mW", "t_settle_us", "insertion_loss_dB", "area_um_mm", "crosstalk_proxy"]
limit_keys = {
    "Ppi_mW": "max_Ppi_mW",
    "t_settle_us": "max_t_settle_us",
    "insertion_loss_dB": "max_insertion_loss_dB",
    "area_um_mm": "max_area_um_mm",
    "crosstalk_proxy": "max_crosstalk_proxy",
}

def evaluate_grid():
    rows = []
    for p in pdk["platforms"]:
        for L in space["length_mm"]:
            for gap in space["heater_waveguide_gap_um"]:
                for width in space["heater_width_um"]:
                    rth = p["rth0"] * (gap / 2) ** 0.8 * (4 / width) ** 0.5
                    tau = p["tau0_s"] * (gap / 2) ** 1.3 * (4 / width) ** 0.25
                    ppi = lam / (2 * (L * 1e-3) * p["dn_eff_dT"] * rth) * 1000
                    loss = (p["prop_loss_db_cm"] * (L / 10)
                            + p["heater_excess_db"] * math.exp(-gap / 2)
                            + 0.002 * (width - 4) ** 2)
                    area = L * (width + 2 * gap)
                    xtalk = p["crosstalk0"] * math.exp(-gap / 2.5) * (4 / width) ** 0.2
                    rows.append({
                        "platform": p["id"], "L_mm": L, "gap_um": gap, "width_um": width,
                        "Ppi_mW": ppi, "t_settle_us": tau * 4.6e6,
                        "insertion_loss_dB": loss, "area_um_mm": area,
                        "crosstalk_proxy": xtalk, "evidence_class": "ASSUMED_SYNTHETIC"
                    })
    return rows

def assess(row, limits):
    failures = []
    for metric, limit_key in limit_keys.items():
        if row[metric] > limits[limit_key] + 1e-12:
            failures.append(metric)
    return failures

def dominates(a, b):
    return (all(a[k] <= b[k] + 1e-12 for k in objectives)
            and any(a[k] < b[k] - 1e-12 for k in objectives))

def frontier(feasible):
    return [a for a in feasible if not any(
        b is not a and b["platform"] == a["platform"] and dominates(b, a)
        for b in feasible
    )]

def write_csv(name, rows, fields):
    with (ROOT / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

rows = evaluate_grid()
baseline = constraints["baseline"]
annotated = []
for row in rows:
    failed = assess(row, baseline)
    annotated.append({**row, "feasible": "YES" if not failed else "NO",
                      "failed_constraints": ";".join(failed)})

feasible = [r for r in rows if not assess(r, baseline)]
base_frontier = frontier(feasible)
write_csv("constrained_sweep.csv", annotated, list(annotated[0]))
write_csv("constrained_frontier.csv", base_frontier, list(rows[0]))

sensitivity = []
for scenario in constraints["sensitivity_scenarios"]:
    limits = {k: v for k, v in scenario.items() if k != "id"}
    for platform in pdk["platforms"]:
        candidates = [r for r in rows if r["platform"] == platform["id"]]
        accepted = [r for r in candidates if not assess(r, limits)]
        nd = frontier(accepted)
        sensitivity.append({
            "scenario": scenario["id"], "platform": platform["id"],
            "candidates": len(candidates), "feasible": len(accepted),
            "infeasible": len(candidates) - len(accepted),
            "nondominated_feasible": sum(r["platform"] == platform["id"] for r in nd),
            "evidence_class": "ASSUMED_SYNTHETIC"
        })
write_csv("constraint_sensitivity.csv", sensitivity, list(sensitivity[0]))

print("Baseline constraints (ASSUMED_SYNTHETIC):", baseline)
for r in sensitivity:
    if r["scenario"] == "BASELINE":
        print(r["platform"], "feasible=", r["feasible"],
              "infeasible=", r["infeasible"],
              "nondominated_feasible=", r["nondominated_feasible"])
print("Wrote constrained_sweep.csv, constrained_frontier.csv, constraint_sensitivity.csv")
print("WARNING: synthetic pedagogical results only; not physical or PDK evidence.")
