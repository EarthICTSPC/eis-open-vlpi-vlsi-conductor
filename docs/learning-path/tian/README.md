# Tian Learning Path: PIC → PTC → VLPI → VLPI–VLSI

**Earth ICT, SPC (EIS) — educational and engineering reading path**

This series moves from photonic integrated-circuit foundations to photonic tensor computing, then to video inference and heterogeneous VLPI–VLSI co-design. It uses Tian et al.'s published photonic-computing work as an important research reference while making the boundary between published results and EIS work explicit.

## Course map

| Chapter | Level | Focus | Prerequisite / outcome |
|---|---:|---|---|
| [Tian 101 — PIC Foundations](TIAN-101-PIC-FOUNDATIONS.md) | 101 | SOI PICs, waveguides, couplers, MZIs, phase/amplitude, detection | Entry point; understand the optical hardware vocabulary |
| [Tian 201 — PTC](TIAN-201-PHOTONIC-TENSOR-COMPUTING.md) | 201 | Balanced interference and photonic tensor operations | 101; derive the core readout relation |
| [Tian 401 — VLPI Video Inference](TIAN-401-VLPI-VIDEO-INFERENCE.md) | 401 | Temporal workloads, KKA, error accumulation, video inference | 201; formulate a workload and evidence contract |
| [Tian 451 — Interference Is All You Need](TIAN-451-INTERFERENCE-IS-ALL-YOU-NEED.md) | 451 | Interference as a computational primitive | Bridge/special topic; assess the limits of the paradigm |
| [Tian 501 — Postgraduate Co-design](TIAN-501-VLPI-VLSI-CODESIGN.md) | 501 | VLPI–VLSI architecture, contracts, lowering, validation | 201 and 401 recommended; formulate a co-design research plan |

The numerical levels are learning-path labels, not academic credit, accreditation, or claims of equivalence to a university course. Chapter 451 is intentionally a bridge topic rather than a prerequisite in a strict linear sequence.

## PTC / KKA reconstruction evidence index

For the current SHA-pinned reconstruction inventory, open the [EIS-TIAN-PTC-RECONSTRUCTION-INDEX-001](../../02-architecture/EIS-TIAN-PTC-RECONSTRUCTION-INDEX-001.md), its [machine-readable manifest](../../02-architecture/EIS-TIAN-PTC-RECONSTRUCTION-MANIFEST-001.yaml), and the [G0 independent-review packet](../../reproduction/EIS-TIAN-PTC-G0-INDEPENDENT-REVIEW-PACKET-001.md). The index distinguishes published-source claims, EIS reconstructions, candidate tensor contracts, PCell scaffolds, and open evidence gaps. It does not imply acceptance or tape-out readiness.

## How to read the evidence

Every chapter should distinguish these categories:

- **PUBLISHED SOURCE** — claims, diagrams, parameters, and results reported by a cited paper or other primary source.
- **EIS RECONSTRUCTION** — a mathematical or computational interpretation made by EIS; not automatically an exact reproduction of the source device.
- **FORMAL RESULT** — a property proved in a named formal system under stated assumptions.
- **SIMULATED** — a result produced by an identified numerical or physical solver with versioned inputs.
- **MEASURED** — data from an identified physical artifact and measurement procedure.
- **HYPOTHESIS / TARGET** — an open question or desired performance, not an achieved result.

A Lean proof establishes the stated mathematical proposition under its assumptions. It does not establish fabrication, physical behavior, performance, energy efficiency, or exact reproduction of a published experiment. Simulation is not measurement; a design target is not a result.

## Research lineage and attribution

“Tian” in the chapter names identifies the research lineage used as a teaching and reconstruction reference. It does not imply that the original authors authored, reviewed, endorsed, or approved EIS material. Cite the original publication directly wherever source-specific claims are made. Do not attribute EIS hypotheses, code, contracts, or results to the paper's authors.

## EIS engineering doctrine

The learning path follows the EIS sequence:

1. Understand the physical transformation.
2. State the mathematical model and assumptions.
3. Define a machine-checkable contract.
4. Prove the mathematical obligations.
5. Test the implementation deterministically.
6. Run simulation only when inputs, evidence gates, and budget permit.
7. Compare against physical measurements when an artifact exists.
8. Qualify only against explicit acceptance criteria and sufficient evidence.

The Conductor is intended to absorb routine complexity and govern tools, agents, transformations, and evidence. It does not turn an unverified tool output into authority.

## Suggested first project

Start with a balanced 50:50 coupler model. Derive the complex output fields, calculate the two output intensities, form the balanced detector difference, and verify the resulting cross term. Then state exactly which assumptions are idealizations and which quantities would need calibration or measurement in a physical device.

No paid simulation or fabrication activity is implied by this learning path.
