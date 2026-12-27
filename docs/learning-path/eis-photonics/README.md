# EIS Open Photonics Learning Path

**Earth ICT, SPC (EIS) — open, asynchronous photonics education**

> Learn the physics. Model the device. Build the circuit. Verify the computation.

GitHub is the canonical curriculum, exercise, submission, and evidence record. Learners can fork this repository and work asynchronously; no cohort schedule or particular LLM is required.

The first continuous teaching project is a **Mach–Zehnder interferometer (MZI)**. The same physical concept is revisited at increasing levels:

| Level | Course | Central question | Learner deliverable |
|---|---|---|---|
| 101 | Photonics foundations | How do fields, phase, and interference behave? | Explanation and hand calculation |
| 201 | MZI modeling | How does a two-coupler interferometer transform fields? | Reproducible model, plots, and tests |
| 301 | PIC design and verification | How does the model become a technology-mapped layout? | Netlist, layout, connectivity and verification evidence |
| 401 | Photonic computation | How can an optical transfer function perform a useful operation? | Reference comparison and evidence package |

These are EIS learning-level labels, not university credit, accreditation, or equivalence to institutional course numbering. Suggested planning effort: 101 ~30 hours, 201 ~60 hours, 301 ~90 hours, 401 ~120 hours. These are estimates, not measured learning-time claims.

## Existing EIS material

- [Tian 101 — PIC Foundations](../tian/TIAN-101-PIC-FOUNDATIONS.md) provides an existing SOI/PIC foundation.
- [Tian 201 — Photonic Tensor Computing](../tian/TIAN-201-PHOTONIC-TENSOR-COMPUTING.md) develops coherent interference and balanced detection.
- [Tian Learning Path](../tian/README.md) is a separate research-lineage path. Its name does not imply authorship, review, endorsement, or approval by the cited researchers.

This EIS path is a general educational sequence. It distinguishes published source claims from EIS teaching material, reconstruction, simulation, formal proof, and measurement.

## Continuous MZI project

The [EIS MZI Project 001](EIS-PHOTONICS-MZI-PROJECT-001.md) is the common thread across all four levels:

1. explain the physical principle and calculate ideal interference;
2. implement a complex-field model and reproducible numerical tests;
3. create a technology-aware circuit representation, layout, and verification;
4. define a computational task, digital reference, quality gate, and energy boundary.

A mathematical model is not a PDK-qualified design; a layout is not extracted connectivity; DRC is not functional correctness; simulation is not measurement.

## Teaching and assessment

Every module should include objectives, prerequisites, a concept lesson, worked example, exercise, expected artifacts, reproducibility instructions, acceptance criteria, and known limitations. Assessment is based on artifacts and evidence, not the identity or confidence of the learner, agent, or LLM. EIS acceptance remains a separate human-governed decision.

## GitHub workflow

1. Fork this repository.
2. Work in a named branch.
3. Preserve source inputs, tool versions, commands, and outputs.
4. Submit a pull request with a concise evidence manifest.
5. Invite independent review and address findings with changes and new evidence.
6. Preserve failures and unresolved questions.

The Conductor may eventually automate assignment, execution, notification, evidence checking, and preservation. The curriculum remains usable without Conductor or MCP access.

## Open and controlled boundary

Publish only material EIS has the right to redistribute. Do not commit NDA PDKs, proprietary process rules, restricted compact models, credentials, confidential foundry data, or third-party material without permission. Document controlled technology identity without copying its contents.

**Theory once. Engineering many times. Evidence every time.**
