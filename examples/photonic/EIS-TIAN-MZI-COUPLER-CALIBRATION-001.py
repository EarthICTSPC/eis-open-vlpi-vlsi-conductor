"""EIS-TIAN-MZI-COUPLER-CALIBRATION-001

Analytical two-coupler MZI calibration study.
No FDTD, cloud job, or FlexCredits are used.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

split_values = np.linspace(0.30, 0.70, 41)
phase = np.linspace(0, 2 * np.pi, 721)
ideal = 0.5 - 0.5 * np.cos(phase)
train_idx = np.arange(len(phase)) % 2 == 0
test_idx = ~train_idx

raw_error_map = np.zeros((len(split_values), len(split_values)))
cal_error_map = np.zeros_like(raw_error_map)
gain_map = np.zeros_like(raw_error_map)
records = []

for i, p in enumerate(split_values):
    for j, q in enumerate(split_values):
        offset = 1 - p - q + 2 * p * q
        modulation = 2 * np.sqrt(p * q * (1-p) * (1-q))
        measured = offset - modulation * np.cos(phase)

        design = np.column_stack([np.ones(train_idx.sum()), measured[train_idx]])
        (intercept, gain), *_ = np.linalg.lstsq(
            design, ideal[train_idx], rcond=None
        )
        calibrated = intercept + gain * measured

        raw_error = np.max(np.abs(measured[test_idx] - ideal[test_idx]))
        calibrated_error = np.max(
            np.abs(calibrated[test_idx] - ideal[test_idx])
        )
        raw_error_map[i, j] = raw_error
        cal_error_map[i, j] = calibrated_error
        gain_map[i, j] = abs(gain)

        records.append({
            "input_split": p,
            "output_split": q,
            "raw_max_error": raw_error,
            "calibrated_max_error": calibrated_error,
            "calibration_intercept": intercept,
            "calibration_gain": gain,
            "noise_amplification_factor": abs(gain),
            "physical_output_min": measured.min(),
            "physical_output_max": measured.max(),
            "physical_output_swing": measured.max() - measured.min(),
        })

results = pd.DataFrame(records)
selected = results[
    results["input_split"].isin([0.3, 0.5, 0.7])
    & results["output_split"].isin([0.3, 0.5, 0.7])
]

print("=== SELECTED COUPLER CALIBRATION RESULTS ===")
print(selected.to_string(index=False))
print("\n=== GLOBAL RESULTS ===")
for column in [
    "raw_max_error",
    "calibrated_max_error",
    "noise_amplification_factor",
    "physical_output_swing",
]:
    print(f"{column}: {results[column].agg(['min', 'max']).to_dict()}")

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, values, title in [
    (axes[0], raw_error_map, "Before affine calibration"),
    (axes[1], cal_error_map, "After affine calibration"),
]:
    contour = ax.contourf(split_values, split_values, values, levels=25)
    ax.set_xlabel("Output combiner cross-port power fraction q")
    ax.set_ylabel("Input splitter cross-port power fraction p")
    ax.set_title(title)
    fig.colorbar(contour, ax=ax, label="Maximum absolute transfer error")
fig.suptitle("MZI coupler imbalance: affine calibration")
fig.tight_layout()
plt.show()

plt.figure(figsize=(7, 5))
contour = plt.contourf(split_values, split_values, gain_map, levels=25)
plt.colorbar(contour, label="Absolute affine calibration gain")
plt.xlabel("Output combiner cross-port power fraction q")
plt.ylabel("Input splitter cross-port power fraction p")
plt.title("Calibration gain (noise-amplification proxy)")
plt.tight_layout()
plt.show()

print("\nModel limitations: ideal lossless static quadrature couplers; "
      "no dispersion, arm loss, phase error, reflections, noise, drift, "
      "or fabrication variation.")
print("No cloud simulation submitted. No FlexCredits consumed.")
