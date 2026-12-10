# EIS Functional Optical Components 001 — Contract v0.2

**Status:** experimental contract; not frozen. F1 is CI-accepted; F2 source audit is in progress. No functional device model is claimed.
**Parent evidence:** F1 CI acceptance, commit `c9f58748726095295c8b21a1dd374629142f5816`.

## 1. Purpose and governing sequence

Advance the MZI scaffold from geometric placeholders to traceable component behavior without allowing assumptions or generic literature values to become device specifications.

**Lower the requirement. Prove the mathematics. Test the implementation. Record the evidence.**

## 2. Evidence rules

1. GDS existence, geometry compilation, or port binding does not establish optical function.
2. Never invent dimensions, material constants, modal indices, losses, phase efficiencies, heater parameters, or process rules.
3. Every parameter carries one of: `SOURCE_REPORTED`, `DERIVED`, `ASSUMED`, `SIMULATED`, `MEASURED`, or `UNKNOWN`.
4. Source-reported values retain source revision, exact locator, units, conditions, wavelength/process, and uncertainty where available.
5. Generic literature context is not automatically applicable to a particular foundry process.
6. A passing analytic or schema test is not an EM simulation, measured device, DRC/LVS result, or foundry qualification.
7. Paid simulations and FlexCredits remain disabled unless separately authorized.

## 3. Component model interface

Each model must declare stable identity/version; named ports and reference planes; wavelength and operating-condition domain; complex transfer/scattering representation and phase convention; power normalization and port ordering; supported loss/reflection terms; parameter units, uncertainty, evidence class and provenance; validity limits; and unknowns.

## 4. Component obligations

- **Waveguide:** complex propagation with explicit phase and loss. Provenance must cover cross-section, material/cladding stack, mode/polarization, wavelength, temperature, effective/propagation index, group index/dispersion where used, propagation loss and uncertainty. Bend behavior is separate.
- **1×2 splitter:** complex two-output response, power division, relative phase, insertion loss, reflection where modeled, and wavelength dependence. Ideal equal splitting remains an `ASSUMED` fixture only.
- **Phase shifter:** complex transfer versus declared control/operating variables. Static phase response does not imply thermal/electrical dynamics or crosstalk.
- **2×2 combiner:** complete complex multiport response with explicit port order, phase convention, coupling, loss and wavelength dependence.

## 5. Verification ladder

| Gate | Objective | Acceptance evidence | Does not establish |
|---|---|---|---|
| F0 | Model contract | Interface, conventions, units, provenance and unknowns | Device behavior |
| F1 | Synthetic analytic fixtures | Deterministic complex-transfer/matrix tests; fixtures labeled `ASSUMED` | Physical performance |
| F2 | Source-backed SOI waveguide | Applicable source-backed parameter record, uncertainty/conditions, model tests; missing data remain blocked | MMI behavior, PCell correctness, foundry qualification |
| F3 | Source-backed splitter, combiner and phase-shifter models | Independent component response data and complex-response tests | Composed MZI performance |
| F4 | Composed MZI | Network-derived composition, port/phase convention, loss accounting, limiting and non-ideal cases | PCell correctness |
| F5 | Functional PCells | Parameter-driven geometry, traceable mapping and port binding | DRC/LVS or optical performance |
| F6 | Local numerical optics | Reproducible, cost-accounted solver evidence | Measured performance |
| F7 | Physical measurement | Calibrated measurements and uncertainty | Foundry qualification by itself |

Gates are sequential. A gate may be marked `BLOCKED` when its required evidence is unavailable; a valid guardrail/schema test does not convert that gate into a device-model pass.

## 6. F2-specific requirements

F2 maintains a machine-readable SOI waveguide parameter record. It separates target-process parameters from literature context. A generic review value cannot be consumed by the device model unless its applicability to the selected process, geometry, mode, wavelength and operating conditions is demonstrated. Until then, the corresponding field remains `UNKNOWN`, and source-backed model enablement remains false.

## 7. Layout and process boundary

Functional PCells must be generated from explicit component parameters and a selected, versioned technology definition. The existing hierarchical GDS identity and port-binding checks remain required. No PCell is called foundry-compatible until layer mapping and design rules are tied to an authoritative PDK revision and independently checked.

## 8. Exclusions

This contract does not claim a reproduction of Tian et al., a qualified SOI PDK, a real MMI, a working phase shifter, optical performance, DRC/LVS, process compliance, foundry acceptance, or physical measurement. No GUI workflow is required; the control path is versioned source, deterministic scripts, and CI.
