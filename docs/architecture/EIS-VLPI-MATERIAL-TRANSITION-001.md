# EIS-VLPI-MATERIAL-TRANSITION-001 — First-Class VLPI Material Transition

**Project:** Earth ICT, SPC (EIS)  
**Status:** Draft architecture and Lean prototype  
**Scope:** Heterogeneous silicon / silicon-nitride photonic architecture  
**Branch:** `research/eis-vlpi-material-transition-001`

## 1. Architectural intent

EIS proposes a heterogeneous VLPI architecture with differentiated primary roles:

- **Silicon (Si): computational integration**, including the Tian-inspired KKA nonlinear optical computation architecture.
- **Silicon nitride (SiN): low-loss interconnection**, including optical distribution, collection and routing between computational regions.

This is an EIS architectural allocation. It is not a claim that silicon cannot be used for interconnection or that SiN cannot support nonlinear optical effects.

The architecture must make the material boundary explicit. A Si-to-SiN transition is not an ordinary same-platform waveguide connection and must not be hidden inside an untyped netlist edge.

## 2. First-class object

The proposed object is:

`EIS.VLPI.MaterialTransition`

It connects two explicitly typed photonic regions whose materials differ. It carries:

1. source and target region identity;
2. a material-indexed optical interface kind;
3. a proof that the source and target materials differ;
4. a transition specification indexed by the exact source and target materials.

The initial Lean prototype is in `formal/vlpi-material-transition-001/EIS/VLPI/MaterialTransition.lean`.

## 3. Transition specification

The prototype's `TransitionSpec` records requirements, not measured performance:

- wavelength interval, in nanometres;
- input and output optical-mode categories;
- polarization assumption;
- maximum permitted insertion loss, represented in milli-decibels;
- maximum permitted reflected-power fraction, represented in parts per million;
- geometry-contract reference;
- technology-binding reference.

The numeric limits are requirements supplied by an approved design source. The prototype deliberately supplies no default wavelength, loss, reflection or geometry values. No values should be inferred from this schema.

The units and conventions must be reviewed before the type is treated as a stable EIS contract. In particular, EIS must decide whether reflected-power ppm, return loss in dB, or another measure is the preferred reflection contract.

## 4. What the type establishes

The Lean type is intended to establish that:

- each region has a declared material and architectural role;
- the role/material allocation follows the current EIS policy;
- a material transition has distinct source and target materials;
- the interface constructor matches the indexed source and target materials;
- the transition specification is indexed by those same materials;
- the wavelength interval is non-empty.

This is an abstract type-level guarantee. It does not establish that a transition can be fabricated or that its performance meets the specified limits.

## 5. What remains external engineering evidence

The type does not prove:

- that a foundry offers the required Si/SiN transition structure;
- that the selected process supports the required layer stack and geometry;
- mode-conversion efficiency;
- insertion loss or reflection performance;
- polarization behavior over the required wavelength range;
- thermal sensitivity or fabrication tolerance;
- layout realizability or physical connectivity;
- measured performance of a fabricated transition.

Those claims require technology-specific implementation, appropriate simulation, physical design verification and—where claimed—measurement.

A technology mapping must bind the abstract transition to an authorized PDK-specific cell or construction and produce evidence tied to exact design and tool revisions.

## 6. PDK separation

The abstract material-transition contract must remain independent of any one PDK.

Open-PDK and restricted GF embodiments must provide separate technology mappings. An open-PDK transition does not establish GF compatibility, and no restricted GF PDK data may be copied into public repositories or public agent workspaces.

The public contract may identify an approved technology-binding reference without disclosing confidential PDK contents.

## 7. Netlist integration

The next design stage should integrate `MaterialTransition` into a typed `VLPI.Netlist` as an explicit graph object or edge annotation. The design must preserve:

- component and region identity;
- typed ports;
- direction and domain compatibility;
- explicit same-material connections;
- explicit cross-material transitions;
- graph connectivity and architectural invariants.

The transition object should not be reduced to a comment, label or untyped connection attribute.

## 8. Verification vocabulary

Proposed EIS gate:

**MTV — Material Transition Verification**

MTV should be decomposed into separate obligations:

1. **Type conformance:** the abstract transition is well-typed and its Lean invariants compile.
2. **Technology correspondence:** the selected PDK mapping implements the required interface.
3. **Physical characterization:** modeled transition performance meets the stated requirements.
4. **Embodiment correspondence:** the realized layout and extracted connectivity correspond to the approved transition.
5. **Measurement correspondence:** fabricated-device measurements, if available, support the measured claims.

A Lean PASS for type conformance must not be presented as a physical or foundry verification PASS.

## 9. Current status

- Architecture proposal: drafted.
- Lean type prototype: authored; compilation not yet observed in CI.
- PDK mapping: not implemented.
- Transition geometry: not specified.
- Optical performance limits: not supplied.
- Simulation: not run.
- Fabrication and measurement: not performed.

This draft is an enabling architecture proposal, not a validated transition design or tape-out approval.
