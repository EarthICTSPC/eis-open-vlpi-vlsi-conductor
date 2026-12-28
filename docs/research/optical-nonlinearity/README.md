# EIS Optical Nonlinearity Contracts 001

**Status:** Draft research and source-attribution gate  
**Contract ID:** `EIS-OPTICAL-NONLINEARITY-CONTRACTS-001`  
**Branch:** `research/eis-optical-nonlinearity-contracts-001`  
**Scope:** Establish source identity and keep three distinct optical-computing mechanisms mathematically separate before writing normative Lean definitions.

## Purpose

EIS has identified three related but non-identical disclosures:

1. **WO2022016918A1** — coherent signal/reference all-optical nonlinear activation using phase shifting and an optical interference network (including an MZI embodiment).
2. **WO2019217836A1 / US20210116781A1 / US11460753B2** — Stanford's optoelectronic activation architecture. The tapped optical signal is converted to an electrical signal, conditioned, and used to phase-modulate a delayed optical signal through an interferometer. The intensity-dependent closed-form activation equation commonly cited as Eq. (8) belongs to this family, **not** to WO2022016918A1.
3. **Tian et al., PhotoniX (2025)** — Kramers–Kronig attention (KKA), using amplitude/phase-coupled optical fields and interference as part of a transformer attention approximation.

These are separate source records and separate computational contracts. Similar use of phase, interference, MZIs, or the word "nonlinear" does not establish mathematical equivalence, anticipation, derivation, or patent dependence.

## Normative separation

| Namespace proposed for future Lean work | Source | Initial mathematical target |
|---|---|---|
| `EIS.Nonlinear.PatentWO2022016918` | WO2022016918A1 | Coherent signal/reference fields, phase-shifter stages, beam splitters/MZI, complex output fields and output intensities |
| `EIS.Nonlinear.PatentWO2019217836` | WO2019217836A1 family | Tapped optical power, O/E conversion, electrical conditioning, bias and phase modulation; Eq. (8) only after transcription verification |
| `EIS.Nonlinear.KKA` | Tian et al. 2025 | Scalar interference and balanced-detection cross term; separately specified amplitude/phase coupling; tensor/RFF attention semantics |

The namespace names are provisional EIS identifiers, not assertions about ownership or novelty.

## Evidence boundary

This first artifact freezes source attribution and the separation rules. It does **not** yet provide:
- typechecked Lean definitions or theorems;
- exact, machine-transcribed patent transfer matrices;
- a complete Kramers–Kronig spectral model;
- exact authors' PyTorch tensor operator semantics or SI-2 reconciliation;
- a physical device refinement, PDK mapping, netlist, layout, GDS/OASIS, DRC/LVS, simulation, measurement, energy result, or fabrication evidence.

## Read next

- [Source register](sources.md)
- [Acceptance gates](acceptance-gates.md)

## Operating rule

Source identity first. Equation transcription second. Lean definitions third. Proofs fourth. Physical refinement and tape-out evidence remain separate.

**Theory once. Engineering many times. Evidence every time.**
