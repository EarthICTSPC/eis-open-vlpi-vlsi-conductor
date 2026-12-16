# EIS-PHOTONIC-EMBODIMENT-MATRIX-001

**Status:** DRAFT  
**Version:** 0.1.0  
**Owner:** Earth ICT, SPC (EIS)  
**Authority:** Research contract; no device, architecture, or tapeout qualification  
**Dependency:** Consumes operation requirements from `EIS-APPLICATION-WORKLOAD-MATRIX-001`; does not select a device before workload characterization.

## 1. Purpose

Compare physical embodiments capable of implementing the mathematical operations identified by the EIS application/workload matrix.

The matrix answers:

> Given a specified operation, operand schedule, numerical tolerance, and system boundary, which photonic or hybrid embodiment can implement it with acceptable accuracy, bandwidth, stability, control overhead, and total energy?

The 2025 Tian MZI-based photonic transformer chip is a reference implementation, not the definition of the only permissible physical embodiment.

## 2. Governing principles

1. **Function first, device second.** Compare embodiments against the same mathematical transfer-function and system-interface contract.
2. **Patent disclosure is not experimental evidence.** Patent-listed embodiments are candidates until fabricated, simulated with adequate validation, or measured.
3. **No one-dimensional optimization.** Area, loss, bandwidth, energy, noise, precision, tuning, thermal stability, yield, and packaging must be considered together.
4. **Count all overhead.** Include laser/source, coupling, splitting, modulation, bias, tuning, calibration, detector, TIA, control, conversion, and data movement where applicable.
5. **Preserve provenance.** Use `SOURCE_REPORTED`, `SIMULATED`, `MEASURED`, `REPRODUCED`, `INFERRED`, or `UNRESOLVED` for each result.
6. **Do not transfer parameters between platforms.** SOI, SiN, III-V, and hybrid processes require their own PDK, models, corners, and measured evidence.
7. **No premature pad count or tapeout topology.** Derive I/O only after the application operand schedule and selected circuit topology are known.

## 3. Scope

Candidate families include:
- Mach–Zehnder interferometer (MZI) networks.
- Microring-resonator (MRR) devices and networks.
- Semiconductor optical amplifier (SOA)-assisted devices.
- Hybrid combinations, including SOI with heterogeneous gain elements.
- Other disclosed or technically justified interferometric, coupler, or resonator structures when they satisfy the same operation contract.

The matrix is not a claim that all listed families implement the same function in the same way. Each candidate must declare its transfer function and operating regime.

## 4. Required embodiment record

Each candidate record MUST include the following; unknown fields remain `UNRESOLVED`.

| Field | Required content |
|---|---|
| `embodiment_id` | Stable identifier and revision |
| `device_family` | MZI, MRR, SOA-assisted, hybrid, other |
| `platform` | SOI, SiN, III-V, heterogeneous, other; process/PDK revision |
| `operation_contract` | Exact workload operation and mathematical input/output relation |
| `transfer_function` | Complex amplitude/phase relation, operating range, bias point, conventions |
| `dynamic_controls` | Data modulation, phase/amplitude tuning, bias, calibration; update cadence |
| `optical_interface` | Wavelengths, modes, ports, coupling, fan-out, insertion/propagation loss |
| `electrical_interface` | Drive voltage/current, bandwidth, control signals, grounds, bias, monitors |
| `detector_interface` | Detector type, responsivity, bandwidth, noise, TIA/receiver assumptions |
| `performance` | Bandwidth, precision, dynamic range, latency, area, optical power |
| `energy_boundary` | Explicit included/excluded components and measurement method |
| `stability` | Temperature/wavelength sensitivity, drift, calibration frequency |
| `noise_error` | ASE, shot/thermal noise, crosstalk, phase error, quantization, other |
| `manufacturability` | Process compatibility, tolerances, yield evidence, packaging |
| `evidence_refs` | Source, model, simulation, measurement, hashes, run identifiers |
| `open_obligations` | Missing parameters and experiments needed |

## 5. Candidate embodiment families

These entries define investigation tracks, not rankings or qualified designs.

### 5.1 MZI reference family

**Role:** Reference embodiment for coherent interference and the published Tian PTC implementation.

Questions:
- Can the required complex transfer function and interference readout be reproduced?
- What are the phase-control count, calibration burden, optical loss, and electrical energy?
- How do splitter/combiner imbalance, phase error, thermal drift, and fabrication variation affect accuracy?
- What is the total cost of data modulation and tuning at the workload's required update cadence?

Record separately:
- Optical data modulation.
- Internal phase programming/tuning.
- Detector/readout.
- Calibration and control.
- Static versus runtime-programmable settings.

The Tian paper's reported MZI topology and results are `SOURCE_REPORTED`, not EIS measurements. Do not assume EIS must copy its heater count, geometry, or package.

### 5.2 Microring-resonator (MRR) family

**Role:** Compact resonant candidate for modulation, filtering, weighting, or nonlinear transfer functions, depending on the actual topology.

Questions:
- Is the target function obtained by through/drop-port response, resonance detuning, coupling control, or a specific combination?
- What usable optical bandwidth and wavelength tolerance remain after accounting for resonance linewidth and drift?
- What tuning energy and calibration cadence are required?
- How do thermal crosstalk, fabrication variation, resonance alignment, and channel spacing scale with parallelism?
- Can the required dynamic range and complex amplitude/phase response be achieved over the workload's operating range?

Do not label an MRR as a drop-in MZI replacement. The specific port topology, transfer function, and system readout must be specified.

### 5.3 SOA-assisted family

**Role:** Candidate where gain, saturation, or carrier-mediated amplitude/phase coupling may provide a useful transfer characteristic.

Questions:
- What is the measured complex amplitude/phase transfer function versus input power, bias current, wavelength, and temperature?
- Does gain saturation produce the required useful nonlinearity, and over what dynamic range?
- What are the penalties from amplified spontaneous emission (ASE), noise figure, gain recovery, distortion, and bias power?
- What thermal load and control overhead result at the target channel count and duty cycle?
- Is heterogeneous III-V integration required, and what are its process, packaging, yield, and reliability implications?

The SOA branch must include electrical bias power, thermal management, optical gain/noise, and integration overhead in the energy boundary. Do not infer an energy advantage from a nonlinear transfer characteristic alone.

### 5.4 Hybrid and composite families

**Role:** Combine device families where no single element efficiently meets all requirements.

Examples to investigate only when workload evidence motivates them:
- SOI MZI interferometric network with ring-based modulation or filtering.
- SOI circuit with heterogeneous SOA gain/nonlinearity.
- MZI reference path with resonant or gain-assisted local transfer elements.
- Electronic preprocessing/postprocessing around a smaller photonic kernel.

For every hybrid, define optical/electrical boundaries, conversion count, synchronization, calibration ownership, and full-system energy. Hybridization must not hide interface or conversion costs.

## 6. Cross-embodiment comparison criteria

Every comparison must use the same operation contract and workload-derived operating point.

| Dimension | Required comparison |
|---|---|
| Mathematical fidelity | Transfer-function error over the full operating domain |
| Complex response | Amplitude and phase behavior, including sign/convention |
| Bandwidth | Data bandwidth and usable optical bandwidth; distinguish them |
| Precision | Effective numerical precision and error distribution |
| Dynamic range | Input/output range before clipping, saturation, or unacceptable error |
| Loss | Coupling, propagation, component, and network loss |
| Noise | Shot, thermal, ASE, crosstalk, phase, and receiver contributions |
| Energy | Per-operation and per-useful-result energy, with full boundary |
| Control | Data drive, tuning, bias, calibration, monitoring, clocking |
| Stability | Temperature, wavelength, aging, drift, recalibration |
| Area | Device and supporting circuit area; include routing and control where known |
| Scaling | Fan-out, channel count, wavelength plan, control/I/O growth |
| Process | PDK availability, design rules, corners, model validation |
| Packaging | Coupling, fiber/edge interfaces, electrical connections, thermal path |
| Evidence maturity | Source-reported, modeled, simulated, measured, independently reproduced |

A candidate cannot be ranked “best” if required comparison dimensions are missing. Use `NOT_COMPARABLE` rather than filling gaps with estimates.

## 7. Transfer-function and measurement contract

For each candidate, specify:
1. Mathematical function (y=f(x;u)), including complex-valued conventions.
2. Input/output domains and normalization.
3. Which variables are runtime data and which are programmed controls.
4. Operating bandwidth, wavelength, optical power, and temperature.
5. Measurement setup, calibration, reference plane, and uncertainty.
6. Fit/model residuals over the entire declared operating domain.
7. Repeatability and drift across time and relevant operating conditions.

For interference-based real-part extraction, state the exact detector equation and sign/conjugation convention. Do not silently interchange real and imaginary cross-terms or alter the operand ordering. The EIS detector/readout convention must be versioned with the operation contract.

## 8. Energy accounting boundary

Report both component-level and system-level energy. Include or explicitly exclude:
- Laser/source and wall-plug conversion.
- Optical coupling and distribution.
- Data modulators and their drivers.
- Phase shifters, ring tuning, SOA bias, and thermal control.
- Photodetectors, TIAs, and receiver electronics.
- DAC/ADC or other electrical/optical conversions.
- Control, calibration, clock, and synchronization.
- Electronic memory, buffering, and data movement.
- Host and orchestration overhead when comparing end-to-end inference.

Do not report a device-only energy number as end-to-end inference energy. Separate measured values from modeled estimates and state uncertainty.

## 9. Acceptance gates

### G0 — Candidate definition
- Candidate family and exact operation are named.
- Transfer function and interface are specified.
- Provenance and unknowns are explicit.

### G1 — Model adequacy
- A model or analytical description exists for the candidate.
- Model domain, assumptions, and calibration source are recorded.
- Model is not treated as validated outside that domain.

### G2 — Numerical/functional validation
- Transfer function is evaluated over the workload-derived domain.
- Error, dynamic range, bandwidth, and noise requirements are checked.
- Readout and detector conventions are explicit.

### G3 — Physical design feasibility
- Platform, PDK, process constraints, layout, and interface assumptions are pinned.
- Required optical and electrical ports and controls are derived from the workload schedule.
- DRC/LVS and relevant layout checks are run where applicable.
- Simulation budget and authorization are explicit.

### G4 — Measured device evidence
- Fabricated-device measurements or independently validated test data are available.
- Measurement setup, calibration, uncertainty, and environmental conditions are recorded.
- No solver-success-only qualification.

### G5 — Workload/system comparison
- Candidate is compared with the electronic baseline under the same workload and quality target.
- End-to-end energy, latency, accuracy, and control overhead are measured or appropriately qualified.
- Any advantage claim is limited to the measured operating envelope.

## 10. Initial research hypotheses (not conclusions)

- **H1:** MZI remains the reference for reproducing Tian's demonstrated interference computation, but may not be the optimal area/control point for every application.
- **H2:** MRR may offer a compact path for selected modulation/filtering functions, but resonance alignment, thermal tuning, and usable bandwidth may dominate system cost.
- **H3:** SOA-assisted amplitude–phase behavior may provide useful nonlinear transfer functions, but gain, ASE, bias power, heat, and hybrid integration may offset the benefit.
- **H4:** A hybrid partition may outperform a single-device-family implementation when application workload mapping is explicit.
- **H5:** The best EIS embodiment may differ by application and by operation within the same model.

These hypotheses remain `UNRESOLVED` until evidence passes the relevant gates.

## 11. Patent and literature source discipline

Patent documents are evidence of disclosed concepts and claimed scope, not proof of fabrication, performance, or commercial readiness.

Initial records to review against their actual claims, descriptions, family relationships, and legal status:
- CN112232504B, “A photonic neural network” (Tian et al. inventors listed in the record). The described MZI, microring, and SOA modulation alternatives are candidate disclosure evidence; each embodiment's realization and performance remain `UNRESOLVED`.
- US12530425B2, “Computing with optical signal.” Treat listed optical matrix-calculation components and embodiments as disclosure evidence only.
- Ye Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025), DOI: 10.1186/s43074-025-00182-7. Treat reported chip structure and metrics as `SOURCE_REPORTED` until independently reproduced.

No legal conclusion about claim coverage, ownership, freedom to operate, or patent validity is made by this research contract.

## 12. Deliverables

1. Machine-readable candidate embodiment records (schema to be added after field review).
2. Versioned mathematical transfer-function contracts.
3. Model and simulation evidence with declared domains and assumptions.
4. Physical interface and control budgets.
5. Energy-accounting worksheets with explicit boundaries.
6. Candidate comparison table linked to workload rows.
7. Open-obligation register and gate decisions.

## 13. Non-claims

This contract does not claim:
- Microring or SOA embodiments have been fabricated or measured as EIS devices.
- Any patent embodiment is proven to outperform the Tian MZI demonstrator.
- A smaller device necessarily yields lower system energy.
- A nonlinear response necessarily improves inference quality or energy.
- Any candidate is ready for tapeout.
- A specific video workload requires a fixed optical pad, port, or detector count.

## 14. Change control

Changes to candidate definitions, transfer-function conventions, energy boundaries, required fields, or acceptance gates require a version increment and rationale. Preserve prior records and measurements; never overwrite evidence.
