# EIS-THERMO-OPTIC-MODEL-EVIDENCE-READINESS-001

**Status:** DRAFT — learning/evidence gate; no numerical Pareto analysis authorised by this document  
**Parent:** `EIS-THERMO-OPTIC-HEATER-PARETO-001` (PR #198)  
**Related comparison:** `EIS-SOI-VS-SIN-THERMO-OPTIC-COMPARISON-001` (PR #199)  
**Owner:** Earth ICT, SPC (EIS)  
**Decision authority:** EIS Conductor and human reviewer

## 1. Purpose

Establish trustworthy, traceable, dimensionally consistent models before calculating a numerical Pareto frontier for thermo-optic heater designs.

The immediate objective is not to identify a winner. It is to determine whether the available source data and models are sufficiently identified, internally consistent, physically scoped, and reproducible to support a fair comparison.

**Current disposition: MODEL TRUST NOT ESTABLISHED / NUMERICAL FRONTIER NOT AUTHORISED.**

## 2. Governing principle

No numerical Pareto ranking is to be calculated or published until the model-readiness gates in this specification pass. Exploratory calculations may be used to debug equations, but must be labelled illustrative and must not be presented as candidate performance or comparative evidence.

Unknown values remain `UNKNOWN`. A missing PDK parameter must not be silently replaced by a textbook value, a value from another process, or an LLM-generated estimate.

## 3. Scope and model boundaries

The model must preserve the complete chain:

`electrical drive → Joule heating → thermal field → material response → effective-index response → optical phase → MZI transfer → readout`

Maintain distinct model layers:

1. Electrical: drive waveform, resistance versus temperature, parasitics, driver efficiency.
2. Thermal: heat generation, thermal conductivity/capacity, boundary conditions, spatial and transient temperature field, heater-to-waveguide coupling, crosstalk.
3. Material: wavelength- and temperature-dependent material response, with core and cladding identified.
4. Optical mode: effective-index response and mode overlap for the actual cross-section.
5. Device: phase accumulation, MZI couplers, arm imbalance, loss, amplitude and complex transfer function.
6. Control/readout: calibration, sensing, detector conventions, update workload and energy boundary.

A material thermo-optic coefficient is not a heater model. An effective-index coefficient is not a thermal resistance. A phase-shift equation is not an MZI amplitude-transfer proof. These interfaces must be explicit.

## 4. G0 — Source identity and licence freeze

For each platform and each model input, record:

- exact repository URL and file path;
- exact commit SHA or tagged release;
- retrieval date and source publisher/maintainer;
- PDK identifier and version;
- licence text/version and permitted use;
- access restrictions, NDA or account conditions;
- file digest (SHA-256 where practical);
- whether the source is normative, illustrative, experimental, or informational.

Initial platform targets:

- SOI silicon: CORNERSTONE `cspdk.si220.cband`.
- SiN comparator: CORNERSTONE `cspdk.sin300`.
- SiEPIC public silicon/SiN process material may be used as a separately identified educational cross-check, never silently substituted for CORNERSTONE process data.

A platform catalogue entry or component name is not evidence that a calibrated heater model, thermal model, or measured device result is included. Inspect the pinned files and identify exactly what is and is not present.

**G0 pass:** source identity, version, licence/access conditions, and provenance are recorded for every input used in a model.  
**G0 fail/blocked:** any material input is unpinned, ambiguous, inaccessible under the stated use, or has unknown provenance.

## 5. G1 — Parameter provenance and dimensional audit

Create a parameter register. Every parameter must include:

| Field | Requirement |
|---|---|
| Parameter ID | Stable unique identifier |
| Symbol/name | Exact model symbol |
| Value | Numeric, interval, distribution, symbolic, or UNKNOWN |
| Unit | Explicit SI unit or dimensionless |
| Source class | SOURCE_REPORTED, PDK_REPORTED, MEASURED, DERIVED, SIMULATED, ASSUMED, UNKNOWN |
| Locator | File, page/section/table/line or measurement record |
| Validity | Wavelength, temperature, geometry, process and operating range |
| Uncertainty | Bounds/distribution and method, or UNKNOWN |
| Digest | Source/artifact digest where available |

At minimum audit resistance and its temperature dependence, voltage/current, electrical power, heater geometry, thermal properties, boundary conditions, material thermo-optic coefficients, effective-index response, wavelength, interaction length, optical loss, and phase.

Perform dimensional checks on every governing equation. For example:

- (P=VI=I^2R) must resolve to watts.
- (Deltaphi=(2pi/lambda)int Delta n_{eff}(x)dx) must be dimensionless.
- Any thermal RC or diffusion model must have consistent time and temperature dimensions.
- Energy must be integrated over a declared time window and expressed in joules.

Check sign conventions, reference temperatures, wavelength conventions, and whether coefficients are material, modal, measured, or fitted effective values.

**G1 pass:** every numerical input has a source class, locator, unit, validity range, and uncertainty status; equations pass dimensional and convention review.

## 6. G2 — Model structure and interface validation

Validate each model layer independently before coupling them.

### 6.1 Electrical model
- Identify whether resistance is constant, temperature-dependent, or measured/fitted.
- State the waveform, drive mode, duty cycle, parasitics and driver boundary.
- Separate heater dissipation from driver/control overhead.

### 6.2 Thermal model
- State whether the model is lumped, spatial, steady-state, transient, or coupled.
- Identify geometry, material stack, cladding, substrate, package and boundary conditions.
- State how heater-to-waveguide transfer and neighbouring-heater crosstalk are represented.
- Do not use a single thermal resistance/time constant outside its demonstrated range.

### 6.3 Material and optical-mode model
- Distinguish core and cladding response.
- State wavelength and temperature dependence and the relevant mode/cross-section.
- Distinguish (dn/dT) from (dn_{eff}/dT).
- Identify whether values are literature-reported, PDK-reported, simulated, fitted or measured.

### 6.4 Device and readout model
- Preserve complex amplitude and phase.
- Include coupler ratios, arm imbalance, propagation loss, phase bias and relevant parasitics.
- Derive MZI transfer and readout convention explicitly.
- Do not identify heater-driven phase tuning with Tian KKA amplitude–phase encoding without a separate derivation.

**G2 pass:** the equations, assumptions, units, validity domains and interfaces are independently reviewable; no hidden substitution or unexplained parameter remains.

## 7. G3 — Cross-platform comparability

Before any numerical comparison, freeze a common functional contract:

- wavelength and polarization conditions;
- target MZI function and port/readout definition;
- required phase range and phase/amplitude tolerances;
- input optical conditions;
- update waveform, update rate, duty cycle and hold time;
- number and activity pattern of neighbouring channels;
- package/ambient temperature domain;
- energy and optical-loss accounting boundary.

Retain the two distinct comparison modes defined in PR #199:

A. same-geometry diagnostic, where physically meaningful and legal;  
B. platform-optimized functional comparison, where each platform may use its own justified geometry but must meet the same functional contract.

Do not compare one platform's heater-only power against the other's driver-inclusive power. Do not compare nominal values for one platform with worst-case values for the other.

**G3 pass:** the functional contract and accounting boundaries are identical, or every unavoidable difference is explicitly explained and the affected comparison is marked INCONCLUSIVE.

## 8. G4 — Reproducibility and independent review

A reproducibility packet must contain:

- pinned source and PDK revisions;
- complete parameter register;
- model source/code and exact revision;
- tool and dependency versions;
- exact commands/configuration;
- input and output digests;
- generated plots/tables and machine-readable results;
- clean rerun instructions and expected outputs.

A second reviewer must independently check source traceability, dimensional consistency, physical assumptions, model boundaries and comparison fairness. The reviewer must be able to reproduce the stated result without relying on the author's narrative.

A successful software rerun proves reproducibility of the computation, not empirical truth of the inputs. A Lean theorem proves the encoded proposition under its assumptions, not the truth of physical parameters. DRC proves only the design rules it checks.

## 9. Lean/formalisation boundary

Lean may formalise:

- dimensional/type constraints where the unit representation supports them;
- symbolic relationships and conditional implications;
- MZI transfer identities and algebraic invariants;
- feasibility predicates and Pareto dominance definitions;
- provenance completeness and evidence-state transitions.

Lean must not turn unverified physical values into axioms or facts. Keep physical parameter assumptions explicit and tagged. Separate:
- theorem about a symbolic model;
- numerical evaluation of that model;
- validation of model parameters against a PDK or measurement;
- validation of the physical device.

These are different evidence claims.

## 10. Machine-readable evidence record

Each model and parameter should be serialisable with fields equivalent to:

`record_id, model_id, model_revision, parameter_id, symbol, value, unit, source_class, source_uri, source_locator, source_revision, source_digest, validity_domain, uncertainty, derivation, tool_version, reviewer_status`.

Each gate result should include:

`gate_id, status, reviewed_scope, evidence_refs, unresolved_items, reviewer, review_date, artifact_digest`.

Allowed gate states: `PASS`, `FAIL`, `BLOCKED`, `INCONCLUSIVE`, `NOT_RUN`.

No gate may pass solely because a field is populated; evidence must support its contents.

## 11. Exit criteria before numerical Pareto calculation

Numerical Pareto calculation may begin only after:

1. G0 source identity/licence freeze passes for both selected platforms.
2. G1 parameter provenance and dimensional audit passes.
3. G2 model structure and interface validation passes.
4. G3 common functional contract and accounting boundaries are approved.
5. G4 clean reproduction and independent review pass.
6. EIS human review records an explicit authorisation to proceed to numerical candidate evaluation.

If any required input or gate remains unknown, the correct outcome is BLOCKED or INCONCLUSIVE. Do not impute a pass.

## 12. Explicit non-authorisations

This specification does not authorise paid simulation, paid data access, foundry engagement, fabrication, procurement, or submission of a design. It does not authorise a change to EIS's SOI-first strategy. It does not declare silicon or SiN superior.

No numerical Pareto winner, physical performance claim, energy-saving claim, or fabrication-readiness claim is established by this document.

## 13. Learning outputs

The learning team should publish a concise report that answers:

1. What did we obtain directly from each pinned PDK?
2. Which physical quantities came from external literature, and under what conditions?
3. Which quantities remain unknown?
4. Which equations are first-principles relations, which are approximations, and which are fitted models?
5. Which assumptions dominate uncertainty?
6. What evidence would be needed to validate each model layer?
7. What can Lean prove, and what remains empirical?
8. Why is a Pareto frontier not yet justified?

The learning report should be understandable to a photonics learner and sufficiently precise for an independent engineering reviewer.

---

**EIS principle: Theory once. Engineering many times. Evidence every time.**
