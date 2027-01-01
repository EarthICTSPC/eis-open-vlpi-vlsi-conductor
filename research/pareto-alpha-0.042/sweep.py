#!/usr/bin/env python3
"""Reproduce the EIS Pareto alpha 0.042 synthetic mock-PDK sweep.

All inputs are invented pedagogical fixtures. This is not a real PDK model.
Python standard library only.
"""
import csv, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
pdk = json.loads((ROOT / "mock_pdk_0.042.json").read_text())
lam = pdk["wavelength_m"]
lengths = pdk["design_space"]["length_mm"]
gaps = pdk["design_space"]["heater_waveguide_gap_um"]
widths = pdk["design_space"]["heater_width_um"]
rows = []

for p in pdk["platforms"]:
    for L in lengths:
        for gap in gaps:
            for width in widths:
                rth = p["rth0"] * (gap / 2) ** 0.8 * (4 / width) ** 0.5
                tau = p["tau0_s"] * (gap / 2) ** 1.3 * (4 / width) ** 0.25
                ppi = lam / (2 * (L * 1e-3) * p["dn_eff_dT"] * rth)
                loss = (p["prop_loss_db_cm"] * (L / 10)
                        + p["heater_excess_db"] * math.exp(-gap / 2)
                        + 0.002 * (width - 4) ** 2)
                area = L * (width + 2 * gap)
                xtalk = p["crosstalk0"] * math.exp(-gap / 2.5) * (4 / width) ** 0.2
                rows.append({
                    "platform": p["id"], "L_mm": L, "gap_um": gap, "width_um": width,
                    "Ppi_mW": ppi * 1000, "t_settle_us": tau * 4.6e6,
                    "insertion_loss_dB": loss, "area_um_mm": area,
                    "crosstalk_proxy": xtalk, "evidence_class": "ASSUMED_SYNTHETIC"
                })

objectives = ["Ppi_mW", "t_settle_us", "insertion_loss_dB", "area_um_mm", "crosstalk_proxy"]
def dominates(a, b):
    return (all(a[k] <= b[k] + 1e-12 for k in objectives)
            and any(a[k] < b[k] - 1e-12 for k in objectives))

frontier = [a for a in rows if not any(b is not a and b["platform"] == a["platform"]
                                      and dominates(b, a) for b in rows)]
fields = list(rows[0])
for filename, data in [("sweep_all.csv", rows), ("pareto_frontier.csv", frontier)]:
    with (ROOT / filename).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(data)

for platform in pdk["platforms"]:
    f = [r for r in frontier if r["platform"] == platform["id"]]
    print(platform["id"], "candidates=", sum(r["platform"] == platform["id"] for r in rows),
          "nondominated=", len(f))
print("WARNING: synthetic pedagogical results only; not physical or PDK evidence.")
