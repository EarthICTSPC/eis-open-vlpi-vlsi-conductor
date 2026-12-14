# EIS Tian-Derived MZI Coupler Calibration Study

**Deliverable:** EIS-TIAN-MZI-COUPLER-CALIBRATION-001  
**Revision:** 0.1.0  
**Evidence state:** computationally-demonstrated (analytical model)  
**Date:** 2026-11-29  
**Architecture reference:** Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX 6, 45 (2025). DOI: [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7).

## 1. Purpose

Determine whether static power-splitting imbalance in an ideal, lossless two-coupler Mach–Zehnder interferometer (MZI) can be compensated by an affine calibration of its measured output power.

This is a bounded analytical sensitivity study. It is **not** a reconstruction of Tian's measured device, a physical simulation, a foundry-qualified design, or evidence that a fabricated device can be calibrated to the same residual.

## 2. Model

Use real power fractions (p) and (q) for the cross-port fractions of the input splitter and output combiner, respectively. Both couplers are represented by the same ideal reciprocal quadrature convention:

[
C(r)=
egin{bmatrix}
sqrt{1-r} & isqrt{r}\
isqrt{r} & sqrt{1-r}
end{bmatrix}.
]

An input field enters port 0. One arm acquires relative phase (phi). The monitored output power is

[
P_{out}(phi)=a(p,q)-b(p,q)cosphi,
]

where

[
a(p,q)=1-p-q+2pq,
qquad
b(p,q)=2sqrt{pq(1-p)(1-q)}.
]

For ideal 50:50 couplers, (a=b=1/2), hence

[
P_{ideal}(phi)=rac12-rac12cosphi.
]

The model is lossless and conserves total output power.

## 3. Calibration

Fit an affine map on interleaved training phase samples:

[
P_{ideal}approx alpha+gP_{out}.
]

Because both ideal and modeled outputs are affine functions of the same cosine, exact recovery is possible in exact arithmetic whenever (b(p,q)
e0):

[
g=rac{1}{2b(p,q)},qquad
alpha=rac12-rac{a(p,q)}{2b(p,q)}.
]

The independent interleaved phase samples test the fitted calibration away from the training samples. Numerical residuals near floating-point precision are expected from this ideal model's algebraic structure.

## 4. Experiment domain and results

Exploratory domain: (p,q\in[0.30,0.70]), sampled on 41 equally spaced values per axis. Phase sweep: 721 samples over (0\le\phi\le2\pi). Calibration training and test samples are interleaved by phase index.

| Input p | Output q | Raw max error | Calibrated max error | Affine gain | Physical output swing |
|---:|---:|---:|---:|---:|---:|
| 0.30 | 0.30 | 0.159997 | 6.66e-16 | 1.190476 | 0.84 |
| 0.30 | 0.70 | 0.159997 | 2.22e-16 | 1.190476 | 0.84 |
| 0.70 | 0.30 | 0.159997 | 4.44e-16 | 1.190476 | 0.84 |
| 0.70 | 0.70 | 0.159997 | 2.50e-16 | 1.190476 | 0.84 |

Across the full sampled domain:
- Worst raw transfer error: **0.15999695384513368**.
- Worst calibrated transfer error: **8.881784197001252e-16**.
- Maximum affine gain magnitude: **1.1904761904761916**.
- Minimum physical output swing: **0.8400000000000001**.
- Maximum power-conservation numerical error: approximately **8.9e-16** in the associated sensitivity experiment.

The gain is a first-order proxy for downstream noise amplification when the calibrated output is used as a measurement. It is not itself a complete noise model.

## 5. Interpretation

**Supported conclusion:** In the stated idealized model, static coupler split imbalance changes the offset and modulation depth of the output cosine. An affine calibration recovers the ideal cosine to floating-point precision over the tested phase samples.

**Important qualification:** Calibration does not restore optical power, recover signal-to-noise ratio, correct drift, or guarantee equivalence of a physical MZI. A calibrated output can have a different physical swing and require gain greater than one.

Matched and complementary imbalances can have the same maximum absolute transfer error while differing in visibility and offset. Therefore, split ratio alone is not a sufficient component acceptance metric.

## 6. Assumptions and limitations

- Lossless, reciprocal, ideal quadrature couplers.
- Static, wavelength-independent splitting fractions.
- No differential arm loss.
- No coupler excess loss, reflections, parasitic modes, or phase error.
- No phase-shifter quantization, actuator error, thermal crosstalk, or drift.
- No detector noise, shot noise, receiver saturation, or calibration uncertainty.
- No fabrication process distribution or yield analysis.
- Affine calibration is applied to one monitored output power, not a full complex optical transfer matrix.
- No claim that this model reproduces Tian's measured MZI or its detailed physical topology.

## 7. Engineering implication

Do not optimize the EIS 1×2 MMI solely for perfect 50:50 splitting. The relevant system question is whether a realizable splitter/combiner pair meets the KKA computational error budget after practical calibration, while retaining adequate optical power, noise margin, stability, bandwidth, and fabrication tolerance.

The next model extension should add, in controlled stages:
1. differential arm loss and coupler excess loss;
2. coupler phase error and phase-shifter offset;
3. wavelength dependence;
4. finite calibration samples, measurement noise, and calibration drift;
5. mapping of residual optical error into the actual KKA computational output.

No numerical MMI acceptance threshold is established by this study.

## 8. Reproducibility

The companion script `EIS-TIAN-MZI-COUPLER-CALIBRATION-001.py` implements the analytical sweep and emits the selected cases and global metrics. It uses NumPy, pandas, and Matplotlib. It does not submit a Tidy3D cloud job and consumes no FlexCredits.

## 9. Related work

- `EIS-TIAN-MMI12-FUNCTIONAL-CONTRACT-001`, revision 0.1.0 (draft): functional requirements for the EIS SOI 1×2 MMI; numerical limits remain undefined.
- `EIS-TIAN-MZI-COUPLER-SENSITIVITY-001`: uncalibrated two-coupler sensitivity study.
- Tian et al. (2025), DOI above: published existence proof for a fabricated and tested photonic transformer chip. This EIS analytical model does not independently reproduce or validate that chip.
