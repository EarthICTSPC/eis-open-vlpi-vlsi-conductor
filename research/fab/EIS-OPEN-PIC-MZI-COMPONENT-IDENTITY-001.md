# EIS-OPEN-PIC-MZI-COMPONENT-IDENTITY-001

Status: IMPLEMENTED IN CI; runtime evidence PENDING. Exact geometric port contract and extracted-netlist equivalence remain OPEN.
Parent: EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001.
PDK source: SiEPIC/SiEPIC_EBeam_PDK at `41e203c440ffc8d6596623e7480e35294796545d`.
Tool source: SiEPIC/SiEPIC-Tools at `2fe876ae8748289b48db628aece3a6bd759de059`.

## Purpose

Record source-level component candidates for the first passive MZI without assuming that similarly named library components have the same implementation, maturity, port contract, or model provenance. This is not a design acceptance record.

## Source observations

### Primary EBeam library

The pinned PDK initializer loads the following libraries: `EBeam`, `EBeam_Beta`, `EBeam-Dream`, `EBeam-SiN`, and `EBeam-ANT`.

The primary `EBeam` library is loaded from `gds/EBeam` and `pymacros/pcells_EBeam`. Its `Waveguide` PCell:
- is declared as `Waveguide`;
- selects a named waveguide type from `load_Waveguides_by_Tech("EBeam")`;
- accepts a path;
- delegates geometry generation to SiEPIC-Tools `layout_waveguide4`;
- therefore depends on the pinned technology's waveguide definitions and the pinned SiEPIC-Tools implementation.

The upstream example `pymacros/Example_scripted_layouts/MZI.py` creates the primary-library cell `ebeam_y_1550` and uses optical pin names `opt1`, `opt2`, and `opt3` in its MZI example. It connects the two Y-branch cells with two waveguide paths. This is evidence of the upstream example's intended component/pin naming, not yet an independently inspected GDS pin geometry or validated EIS contract.

The fixed GDS candidate is `klayout/EBeam/gds/EBeam/ebeam_y_1550.gds`. The corresponding compact-model resource `klayout/EBeam/CML/EBeam/ebeam_y_1550.ice` and lookup/source data are separate artifacts. No optical model is invoked or validated by the first headless smoke test.

### EBeam_Beta MMI

The file `pymacros/pcells_EBeam_Beta/MMI_2x2.py` declares a PCell named `MMI_2x2` in the Beta library. It creates an MMI body and access tapers and inserts four pins named `pin1` through `pin4`. The source places the two input-side pins at the left and two output-side pins at the right, with upper/lower positions determined by the access width parameter.

This is a Beta-library component, not a primary `EBeam` library component. It must not be silently promoted to the first-PIC baseline. Its exact port orientation, layer, pin geometry and parameter constraints still require a headless instantiated-cell inspection.

### EBeam-Dream splitter

The file `pymacros/pcells_EBeam_Dream/ebeam_dream_splitter_1x2_te1550.py` declares a Dream Photonics splitter PCell. Its `produce_impl` loads and flattens the fixed GDS resource `gds/EBeam_Dream/ebeam_dream_splitter_1x2_te1550_BB.gds`. The wrapper source itself does not establish the optical pin labels or port directions. This candidate requires direct inspection of the referenced GDS and its library metadata before any graph contract is frozen.

## Current engineering disposition

1. Keep `EBeam.Waveguide` as the leading routing PCell candidate, subject to a headless instantiation test and extraction of its generated pin/DevRec metadata.
2. Keep the primary-library `ebeam_y_1550` fixed-GDS cell as the leading splitter/recombiner candidate because the pinned upstream MZI example uses it with `opt1/opt2/opt3`. Do not yet freeze port direction or layer assumptions.
3. Keep `EBeam_Beta.MMI_2x2` as a separately classified alternative, not a primary-library default.
4. Keep the Dream 1×2 splitter as a separately classified alternative until its GDS port contract is inspected.
5. Do not rely on proprietary Lumerical/Ansys compact-model files for the first geometry/netlist acceptance gate.

## Implemented headless CI test (runtime pending)

The source-pinned smoke script now instantiates `EBeam.ebeam_y_1550` and two `EBeam.Waveguide` PCells using the upstream MZI example's named `Strip TE 1550 nm, w=500 nm` waveguide type. It extracts the Y-branch optical text pins and Waveguide PCell `pin1/pin2` text pins, builds a two-Y/two-arm hierarchical GDS fixture, and checks that each generated Waveguide PCell endpoint matches the intended Y-branch pin coordinate. The workflow validator now requires the new `mzi_component_instantiation` evidence record in addition to the earlier import and GDS checks.

This is an implementation proposal awaiting execution in GitHub Actions. It is not a PASS until the current-head artifact is downloaded and inspected.

## Acceptance requirements still open

The CI artifact must provide machine-readable evidence for:
- exact library and cell names and PCell parameter declarations;
- actual generated geometry bounding boxes and layers;
- extracted pin labels, pin-recognition layer, pin widths, locations and orientations;
- waveguide type name and generated endpoint pin metadata;
- a small hierarchical MZI fixture and its independently specified abstract expected graph;
- stable normalized graph output and a GDSII round trip.

The current test does **not** yet invoke SiEPIC netlist extraction or compare a tool-extracted graph against the expected graph. It checks physical PCell endpoint text coordinates only. Extracted-netlist equivalence is a subsequent gate.

The test must fail closed on missing/duplicate pins, missing library/cell, unexpected layer mapping, disconnected arms, or graph mismatch. Keep the expected graph independent of the extraction output. Do not infer an optical transfer function from layout geometry.

## Scope boundary

This source inspection does not establish DRC acceptance, optical performance, process compatibility, foundry qualification, yield, energy efficiency or fabrication readiness. No paid simulation, foundry submission, fabrication or tapeout is authorized. PR #161 remains draft and unmerged; human review/approval remains required.

## Runtime failure and correction (2026-12-22)

The first MZI instantiation run, GitHub Actions run `51202153230` at script commit `db9317d0955601b52aa8897f84cb68f55dca1f6a`, failed before any splitter PCell or route geometry was instantiated. The downloaded JSON artifact records:

`AttributeError("'NoneType' object has no attribute 'name'")`

The traceback enters pinned SiEPIC-Tools 0.5.31 `create_cell2`; its fallback reads `ly.technology().name`, but the fixture was created with `pya.Layout()` and had no technology association. This is an environment/layout-binding defect, not a component geometry result. No GDS was present in the artifact; no pin or endpoint claim can be made from this run.

Correction committed as `d0b5202115cb816568bcb34b0af44a27028230b8`:
- Bind the new layout to the already registered EBeam technology through `layout.technology_name = technology.name`, then fail closed unless the association is visible.
- Use KLayout `Layout.create_cell` overloads directly. The pinned SiEPIC `create_cell2` helper accepts only layout, cell name and library name; it does not accept the PCell parameter dictionary used for Waveguide instantiation.
- Remove a stale second generic round-trip block that expected a non-existent `EIS_HEADLESS_ROUNDTRIP` cell and would have overwritten the MZI GDS after the intended fixture round-trip.

The correction is **not yet runtime-verified**. The next workflow artifact must be inspected for actual instantiated component identity, pin coordinates, route endpoint agreement, preserved four-instance MZI hierarchy, and GDS round-trip before any PASS claim.


## Runtime failure after technology-binding correction (2026-12-23)

GitHub Actions run [#51203634705](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51203634705), executing commit `d0b5202115cb816568bcb34b0af44a27028230b8`, completed **FAIL**. The KLayout 0.28.16 install and both pinned SiEPIC checkouts completed; SiEPIC-Tools 0.5.31 and the EBeam PDK initializer loaded. The MZI test then stopped with:

`RuntimeError: Waveguide arm 1 pin contract mismatch: []`

The empty list means the current script's Waveguide endpoint-label extraction found no matching `pin1/pin2` labels in the instantiated Waveguide PCell. This is not evidence that the PCell failed to instantiate, nor evidence of a disconnected optical route: it is evidence that the current extraction assumption is wrong or the expected labels were not generated/visible in the queried cell/layer context. The current artifact must not be treated as an MZI pass.

Run artifact:
- ID: `17609202061`
- Name: `siepic-ebeam-headless-smoke`
- ZIP SHA-256: `5073791179feb2055282555737ac8865a42eb72c1b6b7d8037bce10ddeed92d5`
- The run log shows the script failure and the evidence validator correctly rejected JSON status `FAIL`.

Next repair must inspect the pinned `Waveguide.py` and `layout_waveguide4` output implementation, identify the actual pin-recognition representation (text labels, shape properties, or generated instance/PCell geometry), and make extraction explicit about cell scope and layer. Add diagnostic inventory of all text and shapes on the PinRec layer before changing the assertion. The negative fixture must still reject a missing endpoint. Do not weaken the check to accept an empty set, infer endpoints from the requested path, or mark the test PASS without observed generated pin metadata.


## Source-grounded Waveguide pin-label correction (2026-12-23)

The failure was traced to an incorrect EIS expectation, not a missing pin implementation. Inspection of the exact pinned source established:

- `Waveguide.py` delegates geometry to `SiEPIC.utils.layout.layout_waveguide4`.
- For the selected primitive waveguide type, `layout_waveguide4` delegates to `layout_waveguide3`.
- `layout_waveguide3` calls `make_pin` at the first and last path points with the optical labels **`opt1`** and **`opt2`**, on the technology's PinRec layer.
- The PCell source does not generate `pin1` / `pin2` labels for this implementation.

Therefore the previous script's `pin1/pin2` lookup was invalid for this pinned SiEPIC Waveguide PCell. The test now looks for `opt1/opt2` and updates its abstract graph endpoints accordingly. Commits:
- `50a6292da63b0f32e555c75ad9f16a7afa0ea494` — initial label expectation correction.
- `2798ab7c5a40ccc626f400fef0777096c4dccbae` — corrected both endpoint coordinate lookups and all expected graph labels.

The script correction is source-grounded but remains **runtime PENDING** until the new GitHub Actions run and its downloaded artifact are inspected. This is not a pass claim. The test must still verify actual endpoint coordinates, component instances, and GDSII round-trip; a label-name match alone is insufficient.


## MZI fixture runtime acceptance evidence (2026-12-23)

The corrected source-pinned workflow completed successfully:

- Workflow run: [51205013260](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51205013260)
- Run head SHA: `2798ab7c5a40ccc626f400fef0777096c4dccbae`
- Artifact ID: `17610220757`
- Artifact ZIP SHA-256: `cb06fc82f723296bc34d6a8f04c6ebed094c44cbeab04d11a349fdf198e404ce`
- GDS SHA-256: `829ad0efb259028ac3ca7105be49da27be5738b89a6014b14978edcf9b8730ef`
- JSON SHA-256: `83e538abed049953048a0375570e06d4b205a70927d8039e47ed33a8fa209755`

The downloaded JSON evidence reports PASS for SiEPIC-Tools import (0.5.31), EBeam technology import, five component libraries, MZI component instantiation, and GDSII write/reopen round-trip. It records two Waveguide arms with observed `opt1/opt2` labels and endpoint coordinates matching the intended splitter pins. The top cell is `EIS_PASSIVE_MZI_FIXTURE`, with DBU 0.001 µm.

**Acceptance boundary:** this closes the current component-instantiation and endpoint-label/coordinate smoke gate in the pinned KLayout runtime. The expected abstract connectivity graph is still authored by the fixture test; it is not a SiEPIC-extracted netlist. No optical transfer/function proof, DRC acceptance, formal graph proof, independent second-engine geometry inspection, foundry qualification or fabrication readiness is claimed. The downloaded GDS and JSON hashes were independently recomputed; a second KLayout/GDS engine was not available in the inspection environment.

**Next gate:** run the pinned SiEPIC netlist extraction against the generated fixture, capture its actual extracted component/port/connection graph, normalize it, and compare it against the EIS expected graph. Include negative fixtures for a missing optical pin, disconnected arm, swapped port, and stale/mismatched GDS hash. Keep extraction output as untrusted evidence until Conductor validates provenance and comparison results.
