# EIS-THERMO-OPTIC-HEATER-PARETO-001

**Status:** DRAFT — symbolic framework; no candidate ranked  
**Class:** Research specification / lifting-to-lowering interface  
**Owner:** Earth ICT, SPC (EIS)  
**Decision authority:** EIS Conductor and human reviewer; optimization tools provide candidates, never authority  
**Scope:** Thermo-optic phase control for silicon photonic components, beginning with MZI/KKA-relevant heater structures

## 1. Purpose

Define a reproducible, multi-objective engineering method for comparing thermo-optic heater designs without collapsing distinct engineering outcomes into one arbitrary score.

The initial comparison has five objective families:

1. Minimize electrical power and energy per accepted useful operation.
2. Minimize optical phase and amplitude error.
3. Minimize response and settling time.
4. Minimize optical insertion loss.
5. Minimize thermal drift, instability, and crosstalk.

The output is a feasible Pareto set/frontier, not a universal “best heater.” Different workloads, PDKs, operating conditions, and system boundaries may select different Pareto points.

**No numerical candidate result is asserted by this specification.** Unknown parameters remain symbolic or explicitly UNKNOWN until sourced, simulated, or measured.

## 2. Physical chain: lifting model

The physical chain to be represented and evidenced is:

`electrical drive → Joule heating → temperature field → material/effective-index response → optical phase → MZI transfer function → detected optical response`

At the heater:

- Electrical input: voltage, current, resistance, waveform, duty cycle.
- Heat generation: `P_e(t)=V(t)I(t)`; for an ideal resistive element, `P_e(t)=I(t)^2R(T)`.
- Thermal response: temperature field `T(x,t)`, governed by the selected thermal model and boundary conditions.
- Material response: temperature-dependent refractive index, including the relevant effective-index and modal overlap model.
- Optical phase: for a uniform approximation, `Δφ=(2πL/λ)Δn_eff`; for a nonuniform path, `Δφ(t)=(2π/λ)∫Δn_eff(x,t)dx`.
- Component response: MZI coupler ratios, arm imbalance, phase offsets, propagation loss, and the full complex transfer function.
- Readout: detector responsivity, reference phase, balanced-detection convention, and any calibration or normalization.

The uniform formula is an approximation, not a substitute for a spatial thermal/optical model when gradients matter. The thermo-optic coefficient is not by itself the Tian amplitude–phase coupling law: the component transfer function and the chosen optical encoding must be derived separately.

## 3. Candidate definition and design variables

Each candidate is a versioned design plus its PDK/model context. Candidate variables may include:

- Heater material, sheet resistance, thickness, width, length, shape, and routing.
- Heater-to-waveguide spacing and placement.
- Waveguide geometry, cross-section, length, cladding, and thermal environment.
- MZI arm lengths, coupler ratios, phase offsets, and monitor-tap configuration.
- Driver voltage/current limits, waveform, control resolution, and calibration policy.
- Thermal isolation, substrate/carrier/package choices, and neighbouring heater layout.

The model parameter set must include, where relevant:

- `R(T)`, electrical parasitics, and driver efficiency.
- `dn_eff/dT` or a more complete material/modal response, with wavelength and temperature range.
- Thermal conductivity, heat capacity, boundary conditions, thermal resistance/capacitance or a validated transient thermal model.
- Heater-to-waveguide thermal coupling and the multi-heater thermal cross-coupling matrix.
- Optical propagation loss, coupler imbalance, fabrication offsets, and phase bias.
- Detector and monitor parameters when the system boundary includes readout.
- Parameter uncertainty, process corners, and operating-environment ranges.

Every parameter must carry provenance, units, validity range, uncertainty, and evidence class. Do not silently substitute typical textbook values for a PDK-specific value.

## 4. Five objective families

All objectives are converted to minimization for dominance comparisons. Keep raw metrics as well as normalized metrics.

### O1 — Electrical power and energy

Report at least:

- Steady-state heater electrical power at the required operating point, `P_ss` (W).
- Transition or update energy, `E_update=∫V(t)I(t)dt` (J), with integration window and baseline stated.
- Energy per accepted useful operation, `E_useful` (J/accepted operation), only when the operation definition, duty cycle, update frequency, and allocation boundary are specified.
- Driver/control overhead separately from heater-only power.

Do not treat low steady-state power as equivalent to low update energy. A slow thermal element can have a different energy/update trade-off from a fast element. Report heater-only and system-boundary values separately.

### O2 — Optical phase/amplitude accuracy

Define an application-specific target complex response `H_target` and realized response `H_candidate` over the required operating domain. Report separately:

- Worst-case phase error, `e_phi=max |wrap(phi_candidate-phi_target)|`.
- Worst-case normalized amplitude error, `e_A=max |A_candidate-A_target|/A_scale`.
- Any readout/output error required by the application, with its exact normalization and reference convention.

A scalar accuracy objective may be formed only after the application owner supplies admissible phase and amplitude tolerances. A conservative dimensionless option is `J_acc=max(e_phi/phi_tol, e_A/A_tol)`; feasibility requires `J_acc≤1`. Keep the two raw errors visible so the scalar does not hide which one dominates.

### O3 — Response and settling speed

Report the measured or simulated transient response and define settling consistently. Recommended reporting includes:

- 10–90% rise/fall time where meaningful.
- Time to enter and remain within the application’s phase/amplitude error band.
- Overshoot, ringing, and recovery time.
- Update rate under the specified waveform and neighbouring-heater activity.

The primary speed metric is application-defined settling time `t_settle` (s), not an unqualified thermal time constant. The settling band must be tied to O2 accuracy tolerances.

### O4 — Optical insertion loss

Report optical loss in dB at the specified wavelength(s), polarization, temperature, and operating state. Separate:

- Waveguide/structure propagation loss.
- Heater-induced or geometry-induced excess loss.
- Coupler, bend, transition, and monitor-tap losses.
- Total component-path insertion loss.

Do not mix optical loss with electrical heater power. At system level, account for the additional optical source power needed to compensate loss, using a stated source efficiency and optical power boundary.

### O5 — Thermal stability, drift, and crosstalk

Report separately:

- Worst-case phase and amplitude drift over the defined time/temperature interval.
- Neighbour-induced phase/amplitude perturbation, including the cross-coupling matrix and simultaneous activity patterns.
- Temperature excursion and spatial hot spots.
- Sensitivity to ambient/package temperature, supply variation, and process variation.
- Calibration frequency, calibration time, and calibration energy where applicable.

A candidate can be thermally stable in isolation but unstable in a dense array. Array-level crosstalk must therefore be evaluated at the intended placement and activity density.

## 5. Hard feasibility constraints

Hard constraints are not soft objectives. A candidate outside any mandatory limit is infeasible, regardless of its other advantages.

Examples, to be instantiated by the PDK, application, package, and reliability requirements:

- Maximum local and junction/material temperature.
- Maximum voltage, current, current density, and electrical power.
- Required phase range and phase resolution.
- Phase and amplitude error tolerances.
- Maximum settling time/update deadline.
- Optical insertion-loss budget.
- Maximum thermal crosstalk and drift.
- Reliability limits, duty-cycle limits, and qualified operating envelope.
- Layout/PDK design-rule constraints and spacing rules.
- Package, source, detector, and control-interface constraints.

A DRC pass is evidence of rule compliance only; it is not proof of optical correctness, thermal performance, reliability, or fabrication qualification.

## 6. Pareto definition

Let each feasible candidate `x` have objective vector:

`F(x)=(J_power_energy, J_accuracy, t_settle, L_insert, J_stability)`

where each component is minimized and each term has a documented definition and unit or normalization.

Candidate `x` dominates candidate `y` iff:

- `F_i(x) ≤ F_i(y)` for every objective `i`, and
- `F_j(x) < F_j(y)` for at least one objective `j`.

The Pareto set is the set of feasible candidates not dominated by another feasible candidate. Its image in objective space is the Pareto frontier.

Do not apply arbitrary weighted sums as the default ranking method. If a particular workload needs a final selection, first state its hard constraints and preference/utility model, then show how the selected point changes under reasonable preference variation.

## 7. Robust and uncertainty-aware Pareto analysis

A nominal Pareto frontier is insufficient where process and operating variation can change the ordering.

For each candidate, preserve parameter intervals/distributions and their provenance. Evaluate at minimum:

1. Nominal conditions.
2. Defined process corners.
3. Operating temperature/supply corners.
4. Neighbour-heater activity patterns.
5. Combined worst-case or statistically justified uncertainty cases.

For robust feasibility, require hard constraints to hold over the declared qualification domain, or explicitly label the candidate as nominal-only / conditional. For robust dominance, compare conservative bounds using a declared method; do not mix worst-case bounds for one candidate with nominal values for another.

Monte Carlo results must state sample count, distribution assumptions, seed, model version, and confidence/statistical method. A simulation distribution is not a measured distribution.

## 8. Workload and system boundary

A Pareto point is meaningful only relative to a workload and system boundary. Record:

- Required phase/amplitude target and precision.
- Update frequency, duty cycle, active fraction, and simultaneous channel count.
- Optical wavelength, input power, polarization, and detector/readout assumptions.
- Ambient/package temperature and operating duration.
- Whether the comparison is heater-only, MZI-component, array, package, or end-to-end system.

The end-to-end useful-work-per-joule boundary should include, when present:

- Optical source and source-driver efficiency.
- Heater and driver electrical energy.
- Monitor taps and their optical penalty.
- Photodetectors and readout electronics.
- Calibration and control computation.
- Data movement and supporting electronics.

Report boundary expansions explicitly. Do not claim a system energy improvement from a heater-only result.

## 9. Evidence and provenance contract

Every input and result must be tagged with one of:

- `SOURCE_REPORTED`
- `PDK_REPORTED`
- `ASSUMED`
- `DERIVED`
- `SIMULATED`
- `MEASURED`
- `UNKNOWN`

Each record should include source/document locator, revision, date, units, validity range, uncertainty, tool/model version, and artifact digest where available.

A derived value must identify its inputs and equation. A simulated value must identify the simulator, model, settings, and input deck. A measured value must identify instrument/calibration context, sample identity, test conditions, and raw-data artifact. Do not promote a value to MEASURED because a simulation agrees with it.

## 10. Proposed data record

A machine-readable candidate record should contain, at minimum:

- `candidate_id`, `revision`, `design_digest`, `pdk_id`, `pdk_revision`.
- `workload_id`, `system_boundary`, `operating_domain`.
- `design_variables` and parameter records with units/provenance/uncertainty.
- `hard_constraints` with threshold, comparator, evidence class, and pass/fail/unknown.
- `objectives` with raw metric, normalized metric, unit, method, and evidence class.
- `transient_results`, `thermal_results`, `optical_results`, and `electrical_results`.
- `uncertainty_method`, `model_versions`, `tool_versions`, `artifact_digests`.
- `feasibility_status`: `FEASIBLE`, `INFEASIBLE`, or `INCONCLUSIVE`.
- `pareto_status`: `NONDOMINATED`, `DOMINATED`, or `NOT_EVALUATED`.

Unknown mandatory constraints produce INCONCLUSIVE, not an assumed pass.

## 11. Execution sequence

**G0 — Model and evidence inventory**
- Enumerate the relevant open-PDK and Tian/MZI sources.
- Establish parameter provenance, units, validity ranges, and unknowns.
- Freeze the workload and comparison boundary.

**G1 — Symbolic physics and component model**
- Formalize electrical heating, thermal response, thermo-optic response, phase accumulation, and MZI transfer separately.
- Prove algebraic identities and conditional properties in Lean where appropriate.
- Keep physical parameters as inputs; Lean does not certify their empirical truth.

**G2 — Candidate generation and constraint checking**
- Generate candidate geometries/drive policies from explicit parameter ranges.
- Apply PDK design rules and hard engineering constraints.
- Keep design-rule evidence distinct from optical/thermal evidence.

**G3 — Simulation**
- Run electrical, thermal, and optical models with versioned inputs.
- Evaluate transient, steady-state, crosstalk, loss, and accuracy.
- Produce reproducible artifacts and uncertainty analysis.

**G4 — Pareto analysis**
- Filter infeasible/inconclusive candidates.
- Compute nominal and robust nondominated sets.
- Publish raw metrics, plots/tables, assumptions, and sensitivity to workload/preferences.

**G5 — Measurement correlation**
- Compare against measured test structures or devices when available.
- Record calibration, instruments, samples, raw data, and model discrepancy.
- Update the model only through a versioned, reviewable change.

No paid simulator, foundry service, fabrication, or other spend is authorized by this specification.

## 12. Initial symbolic comparison matrix

No candidates have been populated. This matrix is the required reporting shape:

| Candidate | Power / energy | Phase error | Amplitude error | Settling time | Insertion loss | Drift | Crosstalk | Feasibility |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| H-001 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | INCONCLUSIVE |
| H-002 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | INCONCLUSIVE |
| H-003 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | INCONCLUSIVE |

Candidate IDs are placeholders for future measured/simulated designs, not claims that three designs currently exist.

## 13. Required review questions

1. Is the thermal model sufficiently spatial and transient for the intended heater geometry and update rate?
2. Does the optical model preserve complex amplitude and phase, including fabrication offsets and coupler imbalance?
3. Are the chosen phase/amplitude tolerances derived from an explicit workload?
4. Is the crosstalk matrix validated for array density and simultaneous activity?
5. Are energy accounting boundaries consistent across candidates?
6. Are uncertainty bounds and evidence classes comparable?
7. Does the Pareto analysis preserve all five objective families without hiding a poor metric in a weighted score?

## 14. Acceptance criteria

This specification can be accepted as a framework when reviewers agree that:

- The five objective families and hard constraints are unambiguous.
- The lifting chain and separation of material, thermal, waveguide, MZI, and KKA models are sound.
- Candidate records are reproducible and provenance-complete.
- Nominal and robust Pareto procedures are explicitly defined.
- No unsupported numerical performance or energy claim is made.

A candidate-specific Pareto result requires populated, comparable data and a reproducible evaluation. Until then the status remains **FRAMEWORK DEFINED / FRONTIER NOT COMPUTED**.

---

**EIS principle:** Theory once. Engineering many times. Evidence every time.
