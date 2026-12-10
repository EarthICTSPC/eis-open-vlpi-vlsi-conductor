# F2 SOI Waveguide Source Register — v0.1

**Status:** source audit in progress; device parameterization is BLOCKED.  
**Parent:** F1 CI acceptance, commit `c9f58748726095295c8b21a1dd374629142f5816`.  
**Evidence class:** literature context is `SOURCE_REPORTED`; selected EIS process parameters remain `UNKNOWN`.

## 1. Decision

F2 will not convert generic SOI literature values into a device specification. The first source audit found useful platform context, but it does not provide a complete, process-matched parameter set for the EIS target waveguide. The machine-readable record therefore preserves required device parameters as `UNKNOWN` and blocks a source-backed propagation model from claiming completion.

## 2. Sources reviewed

### S1 — Tian et al., PhotoniX 6, 45 (2025)

Ye Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025), DOI: [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7). [Publisher article](https://link.springer.com/article/10.1186/s43074-025-00182-7).

- Methods, “Chip fabrication and package”: identifies the fabricated chip as using CUMEC's CSiP-180AL platform and describes the MZI/MMI architecture.
- The accessible article text does **not** specify the straight-waveguide cross-section, modal effective index, group index, propagation loss, sidewall roughness, or a wavelength-resolved waveguide model.
- Consequently this paper is a relevant system/process-context source, not sufficient evidence to populate those waveguide parameters. Supplementary information or author/foundry data may contain further details and should be checked before concluding the information is unavailable.

### S2 — Zhang et al., “Towards large-scale programmable silicon photonic chip for signal processing”

[Publisher article](https://doi.org/10.1515/nanoph-2023-0836) (2024; *Nanophotonics*).

- Section 2.1 discusses silicon photonic waveguides and gives general SOI waveguide context, including a commonly used 450 nm width and an approximate propagation-loss statement.
- These are review-level, platform-general statements. They are **not** assigned to the Tian CSiP-180AL process or to an EIS target process.
- The article's generic values are recorded as context only, not as active model parameters.

## 3. Required parameter record

The JSON record deliberately keeps the following device inputs `UNKNOWN`:

- foundry/process and PDK revision;
- silicon device-layer thickness, BOX thickness, etch depth, and waveguide width;
- cross-section class (strip/rib), cladding stack, sidewall angle/roughness;
- wavelength range, temperature, polarization, and mode identity;
- complex effective index or propagation constant, group index/dispersion;
- straight-waveguide propagation loss and uncertainty;
- bend-loss model and validity range (separate from straight propagation).

No default values are permitted. A literature value may become an active parameter only after its source, exact locator, units, measurement/simulation status, geometry, process, wavelength, temperature, and uncertainty are sufficient to establish applicability.

## 4. F2 acceptance criteria

1. The machine-readable source register validates against the required schema.
2. Every populated value has a source ID, locator, units, conditions, and evidence class.
3. Context-only literature observations cannot be consumed as device parameters.
4. Missing target-process values remain `UNKNOWN`; no silent fallback to F1 assumptions.
5. The waveguide transfer model remains disabled as a source-backed model until a complete, applicable parameter set is supplied.
6. CI reports the distinction between a valid source register and a qualified device model.

A passing schema test is only a provenance/guardrail result. It is not a source-backed waveguide model, EM simulation, measured loss, PDK validation, or foundry qualification.

## 5. Next evidence request

To unblock device parameterization, obtain a versioned target SOI PDK/process reference or an authoritative source package that specifies the target waveguide geometry and wavelength/temperature/mode-dependent optical properties. If the intended reference is Tian's CSiP-180AL device, obtain the relevant supplementary material or author/foundry documentation rather than substituting generic SOI review values.

No paid solver, cloud simulation, or FlexCredits are used in F2.

## 6. Update — Tian supplementary information located and reviewed

The 38-page Supporting Information PDF is publicly available at [Supplementary Material 1](https://static-content.springer.com/esm/art:10.1186/s43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf). This changes the evidence status: some target-device geometry and electrothermal behavior are now source-reported.

### T1-SI — SI-3 KKA Chip test
- The designed waveguide cross-section is reported as 450 × 220 nm² (SI-3, p.8). This is a device-level reported geometry; the SI statement does not define the complete foundry cross-section, rib/strip etch profile, or process tolerances.
- TiN heater dimensions are reported as 200 µm length × 2 µm width × 120 nm thickness (SI-3, p.8).
- Heater resistance is reported as around 1 kΩ; the voltage sweep is 0–7 V in 5 mV increments.
- Typical thermal phase-shift efficiency is reported as approximately 20 mW.
- The reported phase-error statistics are mean 0.0017 and variance 0.0295; preserve the authors' stated statistics and do not silently reinterpret the variance as a standard deviation.

### T1-MAIN — operating conditions
- The main paper identifies CUMEC CSiP-180AL and describes the 11-MZI / 33-phase-shifter PTC.
- Experimental measurements use a C-band tunable laser and stabilize chip temperature at 25 ± 0.2 °C.

### What remains missing for F2 waveguide propagation
The supplementary information does not provide (in the inspected text) the waveguide effective index, group index/dispersion, propagation loss, uncertainty, BOX/cladding stack, sidewall profile/roughness, etch depth, or a complete foundry layer-stack definition. The source-backed waveguide transfer model therefore remains disabled. The newly reported geometry is not to be confused with a complete CSiP-180AL PDK design rule.

### New co-design relevance
SI-4 explicitly discusses calibration against fabrication imperfection and thermal crosstalk; SI-6 decomposes the estimated system power into laser, data-loading modulators, receivers and ADCs. This is strong motivation for a coupled VLPI–VLSI search: optical geometry, phase-shifter geometry, electrical drive, thermal coupling, conversion and control costs must be evaluated together. The paper's projected scaling estimates remain `SOURCE_REPORTED` projections, not measured large-scale system results.

