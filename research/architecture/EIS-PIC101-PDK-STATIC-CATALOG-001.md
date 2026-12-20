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
