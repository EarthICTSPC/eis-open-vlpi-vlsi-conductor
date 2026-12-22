# EIS-PIC101-HEADLESS-SIEPIC-SMOKE-001

**Status:** IMPORT/VERSION SMOKE PASS (limited scope)  
**Prerequisite:** PIC101 Lean formal gate PASS on PR #155 head `c5090ea544eb8991060293c424852015258cb691`, pull-request Actions run #41 (`50638238596`).  
**Scope:** Headless KLayout Python, SiEPIC-Tools, and SiEPIC EBeam PDK import/version compatibility only.

## Immutable source pins

- SiEPIC-Tools: `2fe876ae8748289b48db628aece3a6bd759de059`
- SiEPIC_EBeam_PDK: `363fbb52eefa8669100499ab531d3fe7befc4867`
- KLayout Python distribution: `klayout==0.29.12`
- SiEPIC-Tools package metadata at the pinned source: `SiEPIC==0.5.31`
- EBeam PDK package metadata at the pinned source: `siepic_ebeam_pdk==0.4.53`

## Test behavior

The dedicated workflow checks out both source repositories at the reviewed immutable commits, installs the pinned KLayout Python distribution and the two source-tree packages, and runs a read-only Python import/version check.

The smoke script imports `klayout.db`, `pya`, `SiEPIC`, and `siepic_ebeam_pdk`, verifies the expected package versions, and locates the EBeam technology descriptor.

## CI evidence

- PR #156 exact head: `bcab69d073832fe508d6c7f67a46ddbb7a6ccf88`.
- Pull-request Actions run #2: `50643625528` — completed successfully on that exact PR head.
- Job: `headless-import-smoke` — PASS; checkout, package installation, and smoke-test steps all succeeded.
- Observed runtime: Python 3.11.18; KLayout `0.29.12`; SiEPIC `0.5.31`; EBeam PDK `0.4.53`.
- Runtime confirmed the EBeam technology descriptor at `klayout/EBeam/EBeam.lyt` and reported associated technology libraries `EBeam`, `EBeam-ANT`, `EBeam-Dream`, `EBeam-SiN`, and `EBeam_Beta`.
- Script output explicitly reported `LAYOUT_CREATED=false`, `DRC_LVS_RUN=false`, and `SIMULATION_RUN=false`.

Run: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/50643625528

## Explicit non-actions

- No KLayout GUI launch.
- No layout, cell, geometry, GDS, or OASIS generation.
- No PCell instantiation or PDK example execution.
- No DRC, LVS, netlist extraction, optical simulation, or performance evaluation.
- No foundry access, submission, fabrication, tape-out, or measurement.
- No paid compute or external service.

## Interpretation

A passing run establishes only that the selected pinned software components can be imported together in the hosted headless Python environment and that their package versions and EBeam technology descriptor are discoverable. It does not establish PDK operational correctness, process compatibility, DRC/LVS correctness, optical behavior, manufacturability, or foundry acceptance.

A failed import is recorded as a compatibility blocker; it must not be bypassed by silently upgrading source pins or broadening dependencies. Any dependency changes require a reviewed update to this contract and immutable pins.


## CI status correction — later run on updated PR head

**Updated 2026-12-22 after reviewing Actions run #3.**

The earlier PASS above remains valid only for PR #156 head `bcab69d073832fe508d6c7f67a46ddbb7a6ccf88` and run #2 (`50643625528`). It must not be generalized to the later PR head.

- Later PR head: `921890ac2df45ed8c9668c63b2c9f6c5131a4224`.
- Actions run #3: [50645437360](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/50645437360) — **FAIL**.
- Checkout and package installation succeeded; the import smoke step failed while importing `siepic_ebeam_pdk`.
- The package initializer attempted to load `EBeam.lyt` from the installed package directory, but the installed wheel did not contain that technology descriptor:
  `.../site-packages/siepic_ebeam_pdk/EBeam.lyt` (ENOENT).
- The pinned source checkout does contain the technology descriptor under its KLayout technology tree. The smoke script's later source-tree descriptor lookup occurs after the failing import and therefore cannot rescue initialization.

**Current gate disposition: NOT ACCEPTED / compatibility blocker open.** The previous exact-head pass is retained as historical evidence, but the later failing run supersedes any claim that the current PR head passes. Next action is a narrowly scoped, source-pinned packaging/import fix or an explicitly documented source-tree runtime setup, followed by a fresh run on the new exact head. Do not upgrade or change the reviewed source pins to mask the issue.

No layout, PCell, DRC/LVS, netlist extraction, simulation, foundry activity, fabrication or measurement occurred.
