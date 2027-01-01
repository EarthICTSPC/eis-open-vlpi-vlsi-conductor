# EIS-SOI-VS-SIN-THERMO-OPTIC-COMPARISON-001

**Status:** DRAFT — research assignment; not dispatched  
**Parent framework:** `EIS-THERMO-OPTIC-HEATER-PARETO-001` (PR #198)  
**Scope:** Open, source-traceable learning comparison of silicon and silicon-nitride thermo-optic phase-shifter/MZI implementations  
**Authority:** EIS architecture and acceptance criteria remain authoritative. External specialists may contribute evidence and analysis, but do not select the EIS architecture or issue machine verdicts.

## 1. Purpose

Determine, with a fair and reproducible comparison, where SOI silicon and SiN are each advantageous or disadvantageous for heater-driven phase control in an MZI function relevant to the EIS photonic learning path.

This assignment is not designed to prove that SiN is unsuitable. Both silicon and SiN can support heater-driven thermo-optic phase tuning. The comparison must distinguish material response from waveguide geometry, heater placement, cladding, thermal environment, electrical drive, optical loss, and control requirements.

The primary learning question is:

> Given the same optical function and declared operating requirements, what trade-offs arise when that function is implemented on an SOI silicon platform versus a SiN platform?

## 2. Relationship to the parent Pareto framework

Use the objective and constraint model defined by `EIS-THERMO-OPTIC-HEATER-PARETO-001`. Do not create a competing scoring system or collapse the comparison into an arbitrary weighted score.

Report at least these dimensions independently:

1. Electrical power at the declared operating point, including (P_\pi) where meaningful.
2. Energy per useful phase-setting/update operation, with the operation and time boundary defined.
3. Phase range, phase accuracy, and amplitude response at the optical output.
4. Settling time and thermal time constant, with measurement/simulation definitions.
5. Optical insertion loss and excess loss attributable to the tuning structure.
6. Thermal drift, repeatability, and neighbour-channel crosstalk.
7. Footprint and routing/spacing implications.
8. Calibration burden, observability, and control complexity.

Keep hard feasibility constraints separate from objectives. Preserve uncertainty intervals and provenance for every input.

## 3. Platform candidates and evidence boundaries

### 3.1 Primary silicon reference

Use the EIS-referenced CORNERSTONE 220 nm SOI C-band platform:

- PDK identifier: `cspdk.si220.cband`
- Treat its exact PDK repository revision, release, layer map, design-rule files, model files, and licence as inputs that must be pinned and recorded before analysis.
- Do not assume that a generic silicon thermo-optic coefficient is a PDK-specific heater model.

### 3.2 SiN comparator

Use the CORNERSTONE SiN 300 nm C-band platform as the first matched-ecosystem comparator:

- PDK identifier: `cspdk.sin300`
- Pin its exact revision, release, layer map, design-rule files, model files, and licence independently.
- Confirm from the selected release whether the proposed heater component, stack, and thermal models are actually present. A catalogue label or a heater-enabled platform declaration is not, by itself, evidence of a validated heater model.

### 3.3 Independent process cross-check

SiEPIC's public silicon and SiN/openEBL process material may be used as an independent process-education cross-check. Keep it separate from CORNERSTONE evidence. In particular, do not transfer SiEPIC heater metal, cladding, geometry, or process assumptions into a CORNERSTONE design unless the relevant source explicitly supports that transfer.

Useful public starting points (verify current contents and licences at execution time):

- CORNERSTONE PDK ecosystem: https://github.com/gdsfactory/cspdk
- SiEPIC EBeam PDK: https://github.com/SiEPIC/SiEPIC_EBeam_PDK

The above links are discovery starting points, not a declaration that every included file is open for every use. Record the exact licence and permitted use for each artefact.

## 4. Physics model: keep the layers separate

The analysis must separate at least five layers:

1. **Material:** thermo-optic response of the core and cladding materials, including wavelength and temperature dependence where supported.
2. **Optical mode:** effective-index response, mode overlap, confinement, and waveguide cross-section.
3. **Thermal system:** heater-to-waveguide thermal transfer, heat capacity, thermal conductance, boundary conditions, and thermal crosstalk.
4. **Device:** phase shift, insertion loss, amplitude response, MZI transfer function, and any imbalance or parasitic effects.
5. **Control/system:** electrical drive, calibration, sensing, update frequency, energy accounting, and useful-work definition.

A material coefficient alone cannot establish heater power, Pπ, response time, or device-level accuracy. Do not equate a larger material (dn/dT) with a universally superior phase shifter.

Use a symbolic phase model such as

[
\Delta\phi(\lambda)=\frac{2\pi L}{\lambda}\Delta n_{\mathrm{eff}}(T,\lambda),
\]

and make the effective-index and thermal-transfer dependencies explicit. Where a simplified linear model is used, state its operating range and assumptions. Keep measured, PDK-reported, simulated, literature-reported, assumed, and derived values distinct.

## 5. Fair comparison protocol

Perform two comparisons. Neither may replace the other.

### A. Same-geometry diagnostic

Where meaningful and physically legal, compare equivalent heater and waveguide geometry to help isolate material/platform effects. State clearly when a geometry is not manufacturable or not a valid optical design on one platform. This is a diagnostic comparison, not necessarily a practical design contest.

### B. Platform-optimized functional comparison

Allow each platform to use its own legal and technically justified waveguide cross-section, heater geometry, cladding, and spacing. Require both candidates to implement the same declared optical function and satisfy the same system-level requirements.

For both comparisons:

- Use the same wavelength band, target phase range, optical input conditions, MZI function, output definition, and accuracy requirement.
- Define the phase-setting workload, duty cycle, update rate, hold time, and number of neighbouring active channels.
- Record optical and electrical boundary conditions.
- Include heater routing, thermal isolation, monitor taps, and calibration overhead when they are part of the declared implementation.
- Report missing models and unknown parameters explicitly; do not fill gaps with invented values.
- Do not claim a winner when the evidence does not establish one.

## 6. Required learning deliverables

The assigned specialist or learner team must return:

1. **Source and licence register:** exact PDK commits/releases, source URLs, licences, access conditions, model provenance, and retrieval date.
2. **Platform fact sheets:** silicon and SiN stack/cross-section, cladding, heater materials and placement, supported wavelength range, and documented design rules.
3. **Physics note:** material-to-effective-index-to-temperature-to-phase derivation, with assumptions and dimensional checks.
4. **Device models:** parameterised heater, waveguide, and MZI models. Identify which equations are source-reported, derived, simulated, or assumed.
5. **Comparison matrix:** all metrics in Section 2, including uncertainty and missing-data markers.
6. **Pareto analysis:** feasibility first, then non-dominated candidates. No arbitrary weighted sum and no unsupported universal ranking.
7. **Lean proposal:** types and theorem statements that capture symbolic constraints and valid implications. Do not encode unverified platform numbers as axioms or facts. A Lean proof of a symbolic model does not validate its physical parameters.
8. **Reproduction packet:** exact commands, tool versions, input hashes, generated outputs, and a clean rerun procedure.
9. **Learning report:** explain what the comparison establishes, what it does not establish, and what evidence would change the conclusion.

## 7. EIS acceptance gates

- **G0 — Source identity:** exact source and PDK revisions are pinned; licence/access terms are recorded; no ambiguous version substitution.
- **G1 — Model provenance:** every numerical input has a source class and locator; unknowns remain unknown.
- **G2 — Physics consistency:** units, equations, sign conventions, operating ranges, and thermal/optical boundaries are reviewed.
- **G3 — Functional equivalence:** both candidates implement the same declared optical function and meet the same declared requirements, or the reason for infeasibility is evidenced.
- **G4 — Reproducibility:** a clean rerun reproduces the reported artefacts and comparison outputs.
- **G5 — Independent review:** a reviewer checks source traceability, model assumptions, and comparison fairness without relying on the author’s conclusions.
- **G6 — EIS disposition:** ACCEPT, REJECT, or INCONCLUSIVE is determined from the evidence record. An LLM or specialist recommendation cannot override the EIS acceptance process.

A DRC pass is not circuit correctness. A simulation is not a measurement. A PDK example is not automatically a validated device model. A Lean theorem proves only the encoded proposition under its stated assumptions.

## 8. Explicit exclusions and authorisation boundary

This assignment does not authorise:

- paid simulation, foundry access, tape-out, fabrication, or procurement;
- submission of designs to a foundry;
- changing or replacing the EIS SOI-first strategy;
- claiming that SiN cannot be heater-tuned;
- claiming universal silicon superiority;
- asserting measured energy, speed, accuracy, yield, or thermal performance without corresponding measurement evidence;
- modifying or merging PR #198.

Any paid activity, fabrication submission, or physical experiment requires separate explicit EIS authorisation.

## 9. Initial hypotheses (not conclusions)

The following are hypotheses to test, not facts to assume:

- Silicon's stronger thermo-optic response may permit a smaller or lower-power phase-shifting structure under some conditions.
- SiN may require a different heater geometry, interaction length, or thermal design to meet the same phase target.
- SiN may nevertheless offer advantages in propagation loss, wavelength range, power handling, or other system constraints, depending on the specific platform.
- Platform-level outcomes may be dominated by thermal stack and heater design rather than the core material coefficient alone.
- The best platform may differ between a single phase shifter, a dense MZI array, and a calibrated KKA fabric.

## 10. Completion definition

The assignment is complete when the deliverables are reviewable, the comparison can be reproduced from pinned inputs, and the evidence supports a bounded conclusion or an explicit INCONCLUSIVE result.

The objective is not to crown a material. It is to teach EIS and the wider community how to make a fair, source-traceable, physics-consistent platform decision.

**Theory once. Engineering many times. Evidence every time.**
