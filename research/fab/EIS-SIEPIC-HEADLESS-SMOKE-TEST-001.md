# EIS-SIEPIC-HEADLESS-SMOKE-TEST-001

Status: first source-pinned headless runtime smoke test; Run #4 FAIL at KLayout Technology API invocation; PDK qualification remains OPEN.
Parent: [EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001](../architecture/EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001.md).

## Purpose

Establish a clean, public, no-paid-tool CI path for importing the pinned SiEPIC-Tools and SiEPIC EBeam PDK sources under headless KLayout. This is an installation/runtime gate only. It is not a foundry qualification, a complete DRC signoff, an MZI netlist proof, or fabrication authorization.

## Pinned sources

| Resource | Revision | License evidence |
|---|---|---|
| SiEPIC/SiEPIC_EBeam_PDK | `41e203c440ffc8d6596623e7480e35294796545d` | MIT `LICENSE.md` |
| SiEPIC/SiEPIC-Tools | `2fe876ae8748289b48db628aece3a6bd759de059` | MIT `LICENSE.md` |

The PDK source tree at the pinned revision contains:
- `klayout/EBeam/EBeam.lyt`
- `klayout/EBeam/EBeam.lyp`
- `klayout/EBeam/pymacros/__init__.py`
- `klayout/EBeam/drc/SiEPIC_EBeam_DRC.lydrc`

The prior installed-package observation that `EBeam.lyt` was absent is therefore a packaging/install-path discrepancy, not evidence that the pinned upstream source lacks the file. The workflow checks out the exact source revisions and imports directly from those source trees.

## Automated first gate

Workflow: `.github/workflows/eis-siepic-headless-smoke-001.yml`

Script: `scripts/ci/siepic_ebeam_headless_smoke.py`

It checks:
1. KLayout batch runtime availability.
2. SiEPIC-Tools Python package import and version.
3. EBeam technology registration from the pinned PDK source.
4. EBeam PCell library registration.
5. GDSII write, reopen and geometry round-trip.
6. A machine-readable JSON evidence artifact.

All source checkouts are detached at immutable commits. No paid simulation, proprietary DRC deck, network service token, foundry submission or fabrication is used.

## Remaining acceptance gates — deliberately not claimed by this smoke test

| Gate | Current status | Required evidence |
|---|---|---|
| Batch DRC | OPEN | Execute the public EBeam DRC macro against a controlled layout fixture; preserve report database and log; prove the macro consumed the intended input. |
| MZI component identity and ports | OPEN | Inspect the pinned PCell library definitions and establish exact splitter, waveguide, recombiner cell IDs, port names, directions, layers and model domains. |
| Netlist extraction | OPEN | Run the pinned SiEPIC extraction on a hierarchical MZI fixture and capture the extracted graph plus tool log. |
| Formal graph comparison | OPEN | Compare extracted component/port edges against a separately versioned EIS expected graph; fail on missing, extra, dangling or type-incompatible edges. |
| Negative fixtures | OPEN | Disconnected arms, invalid/missing ports, wrong layer assignment and geometry violations must each trigger the intended distinct failure. |
| Replay | OPEN | Re-run from clean pinned inputs and compare normalized graph, GDS geometry and evidence digests. |

Do not represent these OPEN items as passed merely because the source import and basic GDS round-trip pass.

## Rule discrepancy

The pinned EBeam DRC macro contains a 60 nm Si width threshold and a 70 nm Si spacing threshold (with a tolerance parameter). The macro's nearby comment and the public OpenEBL description do not align cleanly. Keep the discrepancy explicit. Do not rewrite or relabel the upstream rule as a foundry-approved EIS rule. If EIS adds a conservative 70 nm width/spacing contract, label it as an EIS test assumption, not as a foundry interpretation.

## CI run evidence history

### Run #4 — FAIL (runtime API invocation)

- Workflow run: [51195387120](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51195387120)
- Job: `source-pinned-headless-smoke` (job ID `158124698285`)
- Head SHA: `d24293e019810c8311345b76b4287edc583fef1a`
- Artifact: `siepic-ebeam-headless-smoke` (artifact ID `17606781276`)
- Artifact digest reported by GitHub: `sha256:d6b773e7…` (prefix retained from the run record)
- Artifact JSON: `status=FAIL`; SiEPIC Tools import check = PASS.
- Exact error: `TypeError("descriptor 'load' for 'Technology' objects doesn't apply to a 'str' object")`.
- Traceback location: `scripts/ci/siepic_ebeam_headless_smoke.py:45`, at `pya.Technology.load(technology_file)`.
- Consequence: no EBeam technology registration, PCell-library registration, or GDSII round-trip pass is established by Run #4.
- Interpretation: this confirms an incorrect invocation of the KLayout Python binding. It does not confirm the earlier hypothesis that `Technology.load()` loads an object without registering it.

### API probe — observed (runs #5 and #6)

- Diagnostic commit: `b268640e457f0d4c0dfd1ab19bae3e1f142f6dfd`.
- Runs: [51198608792](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51198608792) and [51198651611](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51198651611); both completed FAIL at the same old invocation after emitting the probe.
- Installed runner runtime: `KLayout 0.28.16`.
- Probe confirms `pya.Technology.create_technology` exists. Its binding documentation says it creates a new empty technology with the given name and that the new technology is already registered.
- Probe confirms `pya.Technology.load` exists and its documentation says it loads the technology definition from a file; the observed TypeError establishes that it is an instance method, not callable as `pya.Technology.load(path)`.
- Registration fix now uses `pya.Technology.create_technology("EBeam")`, then `technology.load(technology_file)`, then asserts `technology_by_name("EBeam")` is non-null.
- The KLayout API probe remains embedded in the JSON evidence. PCell initialization and GDSII round-trip checks are retained.
- CI now includes an `if: always()` evidence validator requiring `status == "PASS"` and all runtime/PCell/GDSII check statuses before the artifact can be considered a successful job.
- The JSON writer now emits a real newline terminator.

The registration call is a probe-supported API correction, but it is not yet a runtime pass. Current-head CI must complete and its artifact must be inspected before accepting this gate.

## Evidence classification

- Source revisions and checked-in license files: SOURCE_REPORTED.
- CI import and round-trip result: MEASURED by the GitHub Actions runner, tied to its exact run and artifacts.
- No claim of optical transfer behavior, physical correctness, foundry correlation, yield, performance or energy efficiency.
- GDSII is a digital design artifact only; it is not a fabrication release.

## Acceptance

This document becomes ACCEPTED only after the current PR head has successful CI for the first runtime gate and a separate human review accepts the remaining DRC/netlist/formal/replay evidence. PR remains draft and unmerged pending that review.
