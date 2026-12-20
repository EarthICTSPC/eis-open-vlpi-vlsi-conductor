# EIS-PIC101-PDK-STATIC-CATALOG-001

**Status:** DRAFT / SOURCE-INVENTORY CONTRACT ONLY  
**Prerequisites:** PIC101 Lean structural gate PASS (PR #155); headless KLayout/SiEPIC import/version smoke PASS (PR #156, Actions run #2).  
**Source baseline:** SiEPIC EBeam PDK commit `363fbb52eefa8669100499ab531d3fe7befc4867`; SiEPIC-Tools commit `2fe876ae8748289b48db628ae3ce6a3bd759de059`.

## Purpose

Build a source-hash-backed, read-only catalog of candidate EBeam technology components that may correspond to the abstract PIC101 MZI graph. This is a discovery and compatibility assessment, not a layout implementation.

## Candidate source locations discovered in the pinned PDK tree

The following paths exist in the pinned repository tree. Their component semantics, optical port definitions, process layer mapping, and parameter suitability have **not** yet been verified:

- `klayout/EBeam/pymacros/pcells_EBeam/ebeam_y_1550.py`
- `klayout/EBeam/pymacros/pcells_EBeam/ebeam_dc_te1550.py`
- `klayout/EBeam/pymacros/pcells_EBeam/ebeam_adiabatic_te1550.py`
- `klayout/EBeam/pymacros/pcells_EBeam/Waveguide.py`
- `klayout/EBeam/pymacros/pcells_EBeam/Waveguide_Straight.py`
- `klayout/EBeam/pymacros/Example_scripted_layouts/MZI.py`
- Technology descriptor: `klayout/EBeam/EBeam.lyt`

These are discovery targets only. File names do not establish optical function or qualification.

## Required inventory record

For each candidate, record:

1. Repository, immutable commit, exact path, blob SHA-256 (or Git blob identity plus independently computed SHA-256), and license/provenance status.
2. Source-declared component name and description.
3. Declared optical ports: count, names, direction, type/polarization, wavelength assumptions, and port-coordinate conventions.
4. Parameters and defaults, including geometry and process assumptions.
5. Referenced technology layers and layer/datatype mapping.
6. Dependencies and imports, distinguishing standard library, KLayout API, SiEPIC runtime, and other third-party code/assets.
7. Whether the source is a PCell, fixed GDS cell, script, or example.
8. Evidence class and unresolved questions.

## Read-only source review — initial findings

**Review basis:** immutable SiEPIC EBeam PDK commit `363fbb52eefa8669100499ab531d3fe7befc4867`. The records below are based on source and documentation text retrieved at that commit. No Python module, macro, PCell, example, model, or layout was executed or instantiated.

### Source provenance and findings

| Source path | Git blob SHA-1 | Static finding | PIC101 relevance |
|---|---|---|---|
| `klayout/EBeam/pymacros/pcells_EBeam/ebeam_dc_te1550.py` | `53f35558dbe3fe49e977cab6a35dff8339fc525b` | PCell class `ebeam_dc_te1550`; parameter `Lc` default 10.0; layer parameters `silayer`, `pinrec`, `devrec`, `textl`. Source hard-codes nominal width 500 (database units in implementation), gap 200, radius 5000 and port spacing 2000; emits four pin labels `pin1`–`pin4`. | Four-port directional coupler candidate, not established as broadband 3-dB. Coupling ratio, wavelength response, units/DBU interpretation and process compatibility require separate evidence. |
| `klayout/EBeam/pymacros/pcells_EBeam/Waveguide.py` | `e0eedc7f42d770c982ebeb37bd42f672907f6f1d` | PCell accepts `waveguide_type` loaded from technology waveguide definitions and a `path`; delegates geometry to SiEPIC `layout_waveguide4`. | Candidate routed-arm primitive. Cross-section and layer details are externalized to waveguide technology configuration and are not frozen by this source alone. |
| `klayout/EBeam/pymacros/pcells_EBeam/Waveguide_Straight.py` | `e6817d205e66051c3575991a5f76e6335173f1f0` | Straight waveguide PCell; defaults `wg_length=10000`, `wg_width=500`; configurable Si, PinRec and DevRec layers; emits `pin1` and `pin2`. | Candidate two-port arm segment; units are tied to layout DBU and must be checked against the technology descriptor before use. |
| `klayout/EBeam/pymacros/Example_scripted_layouts/MZI.py` | `4785b61c48d9214eddb900cec23b0a046c505c38` | Example assembles MZI-like structures using grating couplers, Y-branches and waveguides; calls layout creation, writes GDS/OASIS and runs layout checks. | Evidence of an example topology only. **Not executed.** It uses Y-branches with named ports `opt1`, `opt2`, `opt3`, so it does not establish a 2×2 coupler mapping. Its export/check calls are explicitly outside this review. |
| `klayout/EBeam/EBeam.lyt` | `6b9a305ccbe333ef84c6b121991ce5f9273337be` | Technology descriptor identifies EBeam v0.4.53 and database unit `0.001`; the visible connectivity block is empty. | Establishes technology descriptor/version and DBU only. It does not, by itself, establish a process-qualified optical port map or DRC deck. |
| `klayout/EBeam/pymacros/opics_ebeam/__init__.py` | `5248fb98ba42b3b121b4384ef9a0d99d2226c66e` | OPICS model registry maps `ebeam_y_1550` to class `Y` with 3 ports; defines `ebeam_bdc_te1550` with 4 ports and `ebeam_dc_te1550` model with 4 ports. These are compact-model declarations, not proof of a matching KLayout PCell layout implementation. | Confirms the Y-branch model is three-port and that four-port model candidates exist. Do not conflate compact-model declarations with physical layout-cell implementation or validated optical behavior. |
| `docs/components/ebeam/y_branch/y_branch.md` | `a06ba11d0cbd36b721b5b0de73ca5f069bb117f9` | Documents `ebeam_y_1550` as a fixed 50/50 3-dB splitter, with one input and two outputs; describes TE 1550 nm and references experimental reports. | Explicitly a 1×2 Y-branch. **Not a 2×2 substitute.** Performance statements are SOURCE_REPORTED documentation, not independently re-measured here. |
| `docs/components/ebeam/ebeam_adiabatic_coupler/adiabatic_coupler.md` | `2d864b358050926846792ea2c76ece6e3a0dd761` | Documents `ebeam_adiabatic_te1550` and `ebeam_adiabatic_tm1550` as fixed 2×2 broadband adiabatic 3-dB couplers; says fixed component/no parameters; TE/TM experimental result links are present, while numerical bandwidth/insertion-loss entries are TBD in the summary. | **Best documented topology match** for the abstract PIC101 splitter/recombiner. Actual cell source, port names/directions, layer geometry and mapping to KLayout library remain unverified. |
| `klayout/EBeam/pymacros/pcells_EBeam/__init__.py` | `525cddd7dd06a4f0b7121bcd024e2e17b462c6e3` | Library header states fixed GDS cell components are imported from `SiEPIC-EBeam.gds`; it also describes the PCell library and its refactoring. | Supports the possibility that the documented adiabatic component is a fixed GDS library cell rather than a source file named `ebeam_adiabatic_te1550.py`. Does not identify or verify the exact cell definition. |

**Hash qualification:** the identifiers above are Git blob SHA-1 values returned by GitHub for the exact source objects. They are not SHA-256 file digests. A future integrity pipeline should independently compute SHA-256 from retrieved raw bytes and record both identities; do not relabel these Git object IDs as SHA-256.

### Corrected candidate classification

1. **Y-branch:** documented 1×2 splitter; excluded as a direct replacement for the required 2×2 component.
2. **Directional coupler PCell:** four physical pins are declared; coupling length is parameterized. It remains a candidate only, with no verified 3-dB/broadband operating envelope.
3. **Adiabatic 2×2 coupler:** documented topology is the closest match. The exact fixed GDS cell, port identifiers/directions, physical layer geometry and waveguide interface are still unresolved.
4. **Waveguide primitives:** two-port straight and routed-waveguide PCells are candidates for the two arms, but cross-section configuration and dimensional units need a separate source-backed review.

### Gate 3 status

**PARTIAL / NOT ACCEPTED.** Static evidence is sufficient to reject the Y-branch substitution and prioritize investigation of the documented adiabatic 2×2 component. It is not sufficient to accept any physical mapping into PIC101.

Next read-only work:
- locate the exact fixed GDS cell definition and source/library registration for `ebeam_adiabatic_te1550`;
- inspect the component's port names, directions, coordinates, polarization and layer geometry from source metadata or static library records;
- inspect the referenced waveguide technology configuration and confirm its layer/cross-section declarations;
- verify all relevant files' licenses and bundled-model provenance at the pinned commits;
- compute SHA-256 from exact raw file bytes if the retrieval path supports it.

If the exact fixed-cell source or port metadata cannot be recovered without executing PDK code, record the mapping as **UNRESOLVED**. Do not infer missing metadata from a screenshot or example layout.

### Fixed-cell discovery and waveguide technology configuration

A pinned recursive Git tree inventory resolved the location of the adiabatic GDS assets. This is a meaningful improvement over the earlier assumption that the cell source path was simply unknown:

| Artifact | Git blob SHA-1 | Size | Static status |
|---|---|---:|---|
| `klayout/EBeam/gds/EBeam/ebeam_adiabatic_te1550.gds` | `5c1e37b1951853f77f78a97135f7c28e4ce6c835` | 5,072 bytes | Exact fixed-cell artifact exists in the EBeam library directory. Binary content and cell metadata were not decoded. |
| `klayout/EBeam/gds/EBeam/ebeam_adiabatic_tm1550.gds` | `de5bd34762fe18b9834e03a95139c487e00597b3` | 5,072 bytes | Corresponding TM fixed-cell artifact exists. Binary content and cell metadata were not decoded. |
| `klayout/EBeam/CML/EBeam/ebeam_adiabatic_te1550.ice` | `d1f024d81f9bf561df497d942297b0a8eb76d725` | 149,243 bytes | Compact-model artifact exists; not opened or executed. |
| `klayout/EBeam/WAVEGUIDES.xml` | `003e9c9e3df8dc35548b01d0762fd7311c5d5dfe` | 8,123 bytes | Text inspected. Declares “Strip TE 1550 nm, w=500 nm”, CML EBeam, model `ebeam_wg_integral_1550`, Si layer width 0.5, DevRec width 1.5, Waveguide width 0.5, radius 5.0 and S-bend support. |
| `klayout/EBeam/EBeam.lyt` | `6b9a305ccbe333ef84c6b121991ce5f9273337be` | 5,193 bytes | Text inspected. Technology EBeam v0.4.53; DBU 0.001; empty connectivity block. |
| `klayout/EBeam/pymacros/pcells_EBeam/Waveguide.py` | `e0eedc7f42d770c982ebeb37bd42f672907f6f1d` | — | Text inspected. Waveguide PCell choices are loaded from `WAVEGUIDES.xml`; geometry production delegates to SiEPIC `layout_waveguide4`. |
| `klayout/EBeam/pymacros/pcells_EBeam/Waveguide_Straight.py` | `e6817d205e66051c3575991a5f76e6335173f1f0` | — | Text inspected. Two pin labels `pin1` and `pin2`; Si and DevRec layer parameters; integer geometry dimensions interpreted using layout DBU. |

**Important evidence boundary:** Git tree metadata proves the two fixed-cell files exist at these exact paths and records their object IDs and byte sizes. It does not reveal the GDS internal cell name, port labels, orientations, coordinates, layers, or whether the TE cell's optical pins are compatible with the PIC101 graph. No binary GDS was decoded or opened. Thus the source-backed cell mapping is now **artifact-located but port-unverified**.

The waveguide XML does provide a candidate interface configuration for a 1550 nm TE strip waveguide: nominal 500 nm width and 5.0 µm radius, with Si/DevRec/Waveguide components. This is a technology declaration, not proof that the adiabatic coupler cell uses the same cross-section at all four ports. That interface still needs direct cell metadata evidence.

### Example topology clarification

The static MZI example script loads the library cell `ebeam_y_1550` and uses its `opt1`, `opt2`, and `opt3` pins at both ends of the interferometer. It is explicitly a Y-branch-based example and therefore does not establish the adiabatic 2×2 component's port map. The example contains layout creation/export operations, but none were run during this review.

### Updated Gate 3 decision

**PARTIAL / NOT ACCEPTED — exact adiabatic fixed-cell artifacts located; optical port metadata not yet verified.**

The next required evidence is a non-executing, auditable way to inspect the GDS structure (cell names, text labels, pin-recognition shapes, layer/datatype pairs, and pin coordinates/orientations) and compare it to the documented component contract. A binary parser or KLayout read-only file inspection would itself be a new tooling step; it must not instantiate PCells, create or modify a layout, run DRC/LVS, or invoke any simulator. Until such a method is separately approved and bounded, leave the component-to-graph mapping unresolved.

## PIC101 mapping questions

- Can one candidate provide a true 2×2 optical coupler with the required port directions and compatible waveguide interfaces?
- Is the candidate a directional coupler, MMI, Y-branch, or another topology? Do not conflate these.
- Does the pinned PDK provide two suitable couplers for splitter and recombiner roles, or must the abstract graph remain technology-neutral?
- Which waveguide primitive and cross-section are declared, and do they match the coupler ports?
- Are the two arms represented by compatible waveguide segments without assuming a physical path-length difference yet?

No candidate is accepted by name alone. In particular, a 1×2 Y-branch is not a substitute for a 2×2 MMI without an explicit architectural justification and changed graph contract.

## Method and safety boundary

- Read repository source as text only; do not import or execute PDK PCell modules or example scripts.
- Do not instantiate PCells, load/run macros, generate geometry, or create GDS/OASIS.
- Do not run DRC/LVS, netlist extraction, simulation, or performance evaluation.
- Do not fetch or execute bundled commercial compact models or third-party model assets.
- Do not contact foundries, submit design data, fabricate, tape out, or measure.
- No paid compute or external service.

## Exit criteria

The catalog is complete only when each proposed component mapping has exact source provenance and a documented port/layer/parameter review. If no verified 2×2 splitter/recombiner pair exists, retain the abstract PIC101 graph and report the mapping as UNRESOLVED rather than weakening the graph.

A successful catalog does not establish DRC correctness, process compatibility, optical performance, manufacturability, or foundry acceptance. Any subsequent PCell instantiation or layout generation requires a separate explicit gate and separate CI workflow.
