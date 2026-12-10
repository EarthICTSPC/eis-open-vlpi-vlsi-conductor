# EIS Functional Optical Components 001 — Contract v0.1

**Status:** experimental contract; not frozen; no functional optical component implementation is claimed.

**Parent evidence:** GDS component-port-binding gate, commit `dcc29ae101ae9f033ce1e8c14f0c4dc1cb854044`, verified by GitHub Actions Run #41.

## 1. Purpose

Advance the MZI scaffold from geometric placeholders to component models whose optical behavior is explicit, testable, and traceable to source data or declared assumptions.

This work is a separate branch. It must not rewrite the preserved geometric-corridor, declaration-level port-semantics, or hierarchical-GDS binding milestones.

The governing sequence remains:

**Lower the requirement. Prove the mathematics. Test the implementation. Record the evidence.**

## 2. Non-negotiable evidence rules

1. No component is called functional because its GDS cell exists, its ports bind, or its geometry compiles.
2. No dimensions, material constants, modal indices, losses, phase efficiencies, heater parameters, or process rules may be invented to fill gaps.
3. Every parameter must carry an evidence class: `SOURCE_REPORTED`, `DERIVED`, `ASSUMED`, `SIMULATED`, `MEASURED`, or `UNKNOWN`.
4. A source-reported value must retain its source, revision, page/table/figure or data locator, units, conditions, and applicable wavelength/process.
5. Assumptions may support a clearly labeled analytic test fixture. They may not silently become a device specification or foundry design rule.
6. A passing analytic model test is not a passing electromagnetic simulation, measured device, DRC/LVS result, or foundry qualification.
7. Paid cloud simulations and FlexCredits remain disabled unless separately authorized.

## 3. Component model interface

Each optical component must expose a machine-readable model with:

- stable component identity and version;
- named optical ports and their reference planes;
- wavelength and operating-condition domain;
- complex optical transfer/scattering representation, including phase convention;
- power normalization and port ordering;
- insertion loss, reflection, and other relevant non-idealities where supported;
- parameter values, units, uncertainty, evidence class, and provenance;
- validity limits and explicit unknowns.

The complex convention, reference planes, port ordering, and normalization must be fixed before combining component models. A power-only model is insufficient for coherent MZI behavior.

## 4. Component obligations

### 4.1 Waveguide

Required behavior: complex propagation between reference planes, parameterized by physical length and supported modal/material data. At minimum, the model must make phase accumulation and propagation loss explicit.

Required provenance includes geometry, cross-section, polarization/mode, wavelength, effective index or propagation constant, group index where used, and propagation loss. Bend behavior is a separate obligation and must not be inferred from a straight-waveguide model.

Current state: geometry in the parent scaffold is placeholder geometry. Device-grade waveguide parameters are **UNKNOWN** until tied to a selected process stack and authoritative source or measurement.

### 4.2 1×2 splitter

Required behavior: a complex two-output response for the declared input, including power division, relative output phase, insertion loss, reflection where modeled, and wavelength dependence.

An ideal equal splitter may be used only as a synthetic analytic fixture with `ASSUMED` provenance. It is not a substitute for an MMI design or measured response.

Current state: MMI geometry and optical response are **UNKNOWN**.

### 4.3 Phase shifter

Required behavior: a complex transfer response whose phase and loss are functions of explicitly declared control and operating variables. Electrical/thermal dynamics and crosstalk are separate obligations and must not be implied by a static phase model.

Required provenance includes phase efficiency, active length, drive conditions, insertion loss, wavelength, temperature, and relevant bandwidth or time response when claimed.

Current state: device geometry, actuator implementation, phase efficiency, loss, and control model are **UNKNOWN**.

### 4.4 2×2 combiner

Required behavior: a complete complex multiport response with explicit port order, phase convention, coupling ratio, insertion loss, and wavelength dependence. A scalar power split is insufficient for coherent recombination.

Current state: MMI geometry and complex response are **UNKNOWN**.

## 5. MZI composition obligations

The composed MZI model must be generated from the component models and their explicit port connections. It must not contain a separately hard-coded answer that bypasses the component network.

Required checks:

1. Port compatibility and connection orientation.
2. Complex-amplitude propagation through both arms.
3. Phase-shifter control changes the declared complex transfer response.
4. Power accounting is consistent with modeled loss and reflection.
5. Idealized limiting cases are tested using clearly labeled synthetic component matrices.
6. Non-ideal component cases are tested without assuming lossless or perfectly balanced devices.
7. Results include the exact component-model versions, parameter provenance, wavelength, and operating conditions.

The constructive/destructive output-port mapping must follow the chosen combiner matrix and phase convention; it must not be guessed from port names.

## 6. Layout obligations

Functional PCells must replace placeholder rectangles with geometry generated from explicit component parameters and a selected technology/process definition.

The layout implementation must preserve the parent milestone's hierarchical cell identity and port-binding checks. It must also report geometry provenance and the parameter-to-layout mapping.

No PCell may be described as foundry-compatible until its rules and layer mapping are tied to an authoritative, versioned process design kit and independently checked.

## 7. Verification ladder

| Gate | Evidence required | Does not establish |
|---|---|---|
| F0 — model contract | Interface, conventions, units, provenance, unknowns | Device behavior |
| F1 — analytic component models | Deterministic complex-matrix/transfer tests | Physical device performance |
| F2 — composed MZI | Independent network composition and limiting-case tests | PCell correctness |
| F3 — functional PCells | Parameter-driven geometry and port binding | DRC/LVS or optical performance |
| F4 — local numerical optics | Reproducible, cost-accounted solver evidence | Measured performance |
| F5 — physical measurement | Calibrated measurement and uncertainty | Foundry qualification by itself |

Gates are sequential. A later gate cannot retroactively upgrade the evidence class of an earlier one.

## 8. Immediate implementation sequence

1. Define and test the complex-amplitude convention and port-order schema.
2. Implement synthetic ideal waveguide, splitter, phase-shifter, and combiner models strictly as `ASSUMED` fixtures.
3. Verify matrix composition against independently calculated limiting cases.
4. Add non-ideal analytic fixtures with explicit loss and imbalance.
5. Only after the model tests pass, bind source-backed SOI parameters and develop parameter-driven PCells.
6. Preserve all unknown parameters as unknown; request targeted evidence rather than guessing.

## 9. Explicit exclusions

This contract does not claim a reproduction of Tian et al., a qualified SOI PDK, a real MMI, a working phase shifter, optical performance, DRC/LVS, process compliance, foundry acceptance, or physical measurement.

No GUI workflow is required. The intended control path is versioned source, deterministic scripts, and GitHub Actions.
