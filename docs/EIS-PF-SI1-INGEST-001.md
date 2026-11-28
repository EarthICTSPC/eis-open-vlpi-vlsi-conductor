# EIS-PF-SI1-INGEST-001 — Figure S1 schematic graph

**Status:** Initial source-traceable schematic fixture and lowering test; awaiting controlled PhotonForge runtime execution.  
**Fixture:** `EIS-PF-SI1-FIGS1-TEST-001`  
**Authority:** Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX 6, 45 (2025), DOI [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7). Supplementary Information, SI-1, Figure S1 (PDF page 2).

## 1. Source interpretation

Figure S1 is captioned as the structure corresponding to one output-port computing unit. SI-1 describes the optical computing unit using an MMI, a 1×N split-tree, an MZI, an output MMI, and a BPD. The fixture preserves these as distinct functional blocks: source, input MMI, split-tree, two interferometer arms, output MMI, and BPD.

The figure depicts six phase-shifter controls (θ1–θ6) associated with the two interferometer arms. This fixture labels three controls on each abstract arm. The exact physical device-to-control mapping remains subject to a detailed figure/equation review.

This fixture is deliberately limited to one output-port computing unit. It does not represent the full chip inventory (11 MZIs and 33 phase shifters reported in SI-1).

## 2. Explicit abstraction boundary

The port labels `in`, `out`, `arm_a`, and `arm_b` are EIS logical graph labels. They are **not** foundry port numbers, physical MMI port ordering, or a claim about a fabricated PDK component. PhotonForge port centers/orientations in the test are schematic coordinates used only to instantiate graph ports.

The split-tree is represented as one abstract functional block with one input and two logical arm outputs. It is not expanded into the source's detailed 1×N tree topology. The two interferometer-arm nodes are functional abstractions. This test does not expand the MZI into individual couplers, phase-shifter devices, waveguide sections, or crossings. It assigns no scattering matrix or transfer model to any component.

Seven virtual edges describe the source-to-detector optical signal path. A virtual edge is a schematic relationship, not a routed waveguide.

## 3. Controls

The fixture records θ1–θ6 as control metadata on the two arms. They are not exposed as PhotonForge optical ports and are not represented as electrical nets. Exact device-level phase-shifter placement, control wiring, and voltage-to-phase functions remain outside this topology-only gate.

## 4. Deliberately unresolved details

- Foundry-specific MMI port numbering, orientation, dimensions, and scattering matrices.
- Physical realization and detailed port map of the 1×N split-tree structure.
- Waveguide geometry, bend radii, crossings, routing, and layer assignments.
- Exact physical phase-shifter placement and foundry implementation.
- BPD internal optical ports, electrical outputs, and readout model.
- Whether this abstract arm decomposition is sufficient for the full SI-1 S2–S4 transfer equations.

These are not to be filled by guesswork. They require source evidence, formal derivation, or a foundry-authorized PDK definition.

## 5. Test and acceptance

Run in the authorized PhotonForge environment:

```bash
python -m pytest -q tests/photonforge/test_eis_pf_si1_figs1_001.py
```

Expected semantic graph:
- 7 component instances;
- 7 virtual optical edges;
- 0 exposed external optical ports;
- six θ-control labels retained in the fixture.

Pinned hashes:
- Fixture SHA-256: `2a47615710ed59c3a293bbaa214e9a4ec630805de03db08f1a5853433c2d5c2c`
- Expected normalized graph SHA-256: `6e4a1d044d532731ac974f21cf2dfc368a082171e87eb77633c86eaa7248381d`

The test uses the already accepted direct PhotonForge graph API: `Component`, `Reference`, `add_virtual_connection()`, `add_port()`, and `get_netlist()`. It does not use `component_from_netlist()`.

## 6. Separate gates — not claimed by this work

- SI-1 mathematical agreement with Eqs. S2–S4: **NOT TESTED**.
- Optical transfer / complex field response: **NOT TESTED**.
- Physical waveguide layout or routing: **NOT TESTED**.
- DRC, foundry PDK compatibility, or fabrication readiness: **NOT TESTED**.
- Canonical EIS IR binding or Lean theorem authority: **NOT ESTABLISHED**.

The next mathematical gate must independently map the SI-1 equations and phase conventions to a reviewed computational contract. Passing this schematic test cannot substitute for that work.
