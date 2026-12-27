# EIS-PHOTONICS-MZI-PROJECT-001 — One MZI, Four Learning Levels

**Status:** proposed teaching project; not a verified physical design  
**Owner:** Earth ICT, SPC (EIS)

## Purpose and scope

Use one Mach–Zehnder interferometer (MZI) as a continuous learning object from introductory optics through photonic computation. Preserve the same device identity, conventions, and evidence lineage while adding detail.

The teaching reference is an ideal two-coupler MZI: two nominally balanced 50:50 couplers, two arms, differential phase phi, and two output ports. This is a teaching abstraction, not a foundry design, PDK cell, measured component, or claim about EIS hardware.

## Mathematical reference model

Use this unitary coupler convention:

\[
C=\frac{1}{\sqrt{2}}
\begin{bmatrix}1&i\\i&1\end{bmatrix},
\qquad
P(\phi)=\begin{bmatrix}1&0\\0&e^{i\phi}\end{bmatrix}.
\]

The ideal transfer matrix is \(U_{MZI}(\phi)=C P(\phi) C\). For unit-amplitude light entering input port 1, \(x=[1,0]^T\):

\[
y=U_{MZI}(\phi)x=
\begin{bmatrix}(1-e^{i\phi})/2\\i(1+e^{i\phi})/2\end{bmatrix}.
\]

Therefore \(P_1=\sin^2(\phi/2)\), \(P_2=\cos^2(\phi/2)\), and \(P_1+P_2=1\). Port labels and signs depend on coupler convention; preserve this convention or document any transformation. Conservation applies to this ideal lossless unitary model.

## Level 101 — Explain

**Question:** What physical principle makes the MZI controllable?

Tasks: explain coherent fields, amplitude, phase, and intensity; draw and label the two couplers, arms, phase shifter, input and outputs; explain constructive/destructive interference; calculate outputs at phi = 0, pi/2, pi, 3pi/2, 2pi; state why real devices depart from the ideal model.

Deliverable: annotated explanation, diagram, equations, assumptions, and calculation table.

Acceptance: distinguish field amplitude from power; calculate outputs correctly under the declared convention; state the ideal/lossless assumption; make no measurement claim.

## Level 201 — Model

**Question:** Can the ideal device be reproduced numerically and tested?

Tasks: implement C, P(phi), and U_MZI; sweep phi over 2pi; plot both output powers; test the five phase points from 101; test power conservation; add one clearly labeled non-ideal extension such as arm loss or coupler imbalance.

Deliverables: source or notebook, dependency/runtime versions, exact reproduction command, machine-readable output, plots, tests/log, and report separating ideal results from assumptions.

Acceptance: deterministic clean-environment run; analytic agreement within declared tolerance; ideal power conservation passes; non-ideal model is not presented as measured behavior.

## Level 301 — Design and verify a PIC

**Question:** Can the same abstract MZI become a technology-aware photonic circuit?

Tasks: select an openly usable PDK or clearly identified educational abstraction; record PDK/tool/technology versions and license boundaries; define instances, ports, orientations, and connectivity; create layout in KLayout and SiEPIC where supported; run available geometry/design-rule checks; extract or independently reconstruct connectivity; compare extracted and intended netlists; preserve warnings and unsupported checks.

Deliverables: technology declaration, machine-readable netlist/port map, layout source and permitted GDS/OASIS, tool manifest, DRC report, extracted-connectivity report, comparison result.

Acceptance: all ports/endpoints accounted for; intended and extracted connectivity agree or mismatch is reported; geometry-check scope is explicit; no foundry-acceptance or fabrication claim without evidence. Never publish proprietary or NDA-restricted PDK contents.

## Level 401 — Compute and validate

**Question:** Can the MZI transfer function participate in a defined computational task?

Tasks: define a bounded operation (e.g. phase-controlled two-channel power router or two-element linear transform); define input encoding, output, normalization, precision, and quality metric; implement an independent digital reference; compare outputs over a declared input set; add loss, phase error, detector response, and calibration assumptions one at a time; define the full system boundary including electrical drive, E/O, optical source/device, O/E, readout, control, calibration, and data movement.

Deliverables: workload contract/test vectors, digital reference, photonic model/configuration, quality report, boundary diagram/power ledger, reproduction manifest, evidence package.

Acceptance: operation and quality metric explicit; comparison reproducible; unknown costs remain unknown rather than zero; no energy claim from incomplete boundaries; simulation is not called measurement.

## Common submission manifest

| Field | Required content |
|---|---|
| project_id | EIS-PHOTONICS-MZI-PROJECT-001 |
| level | 101, 201, 301, or 401 |
| learner_artifact | Paths to source, model, layout, or report |
| source_inputs | Exact references and versions |
| toolchain | Tool and dependency versions |
| reproduction | Exact commands and environment |
| expected_result | Declared acceptance criteria |
| observed_result | Actual output, including failures |
| evidence_status | PROPOSED, SIMULATED, FORMAL, MEASURED, or UNKNOWN |
| limitations | What was not tested or established |

Completion is not automatic EIS acceptance. Review and acceptance are separate decisions.

## Integrity and licensing

Do not upload credentials, secrets, private keys, or proprietary PDK material. Respect source, software, and PDK licenses. Do not fabricate logs, measurements, or provenance. Preserve negative results and failed tests. Machine-readable source and evidence are authoritative for reproducibility; an image is explanatory.

## Next project tracks

After this MZI project, consider micro-ring resonators/meshes, directional and MMI couplers, balanced detection, photonic convolution, photonic attention (KKA and RFF as distinct architectures), and optical/electronic co-design.
