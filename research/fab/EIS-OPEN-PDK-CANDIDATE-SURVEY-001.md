# EIS Open PDK Candidate Survey and First PIC Selection

**Artifact:** EIS-OPEN-PDK-CANDIDATE-SURVEY-001  
**Version:** 0.1.0  
**Status:** Public-source research; qualification gates open  
**Date:** 2026-12-22  
**Owner:** Earth ICT, SPC  
**Parent:** EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001

## 1. Decision summary

### First PIC functional target selected

Select a **passive C-band SOI Mach–Zehnder interferometer (MZI)** as the first open PIC functional target:

- one 1×2 MMI splitter;
- two routed waveguide arms, one with a declared path-length offset;
- one 2×2 MMI combiner;
- one optical input and two optical outputs;
- no heater, electrodes, detector, laser, packaging or active-device dependency in the first increment.

The public CORNERSTONE `cspdk.si220` library documents this MZI construction and a circuit-model example. The example describes a 100 µm arm path difference, input `o1`, outputs `o2` and `o3`, and a wavelength sweep around the C-band. It extracts a netlist from layout and evaluates the circuit using SAX models. This is a strong reference target for exercising intent, topology, ports, layout, model-backed circuit behavior and GDS output.

### PDK candidate selected for engineering evaluation, not yet qualified

Select **CORNERSTONE `cspdk.si220`** as the first PDK candidate for the MZI vertical slice, subject to the qualification gates in Section 5.

This is a conditional engineering selection, not a claim that the full CORNERSTONE process kit, foundry rule deck, all component data or fabrication rights are open under MIT. The gdsfactory/cspdk software repository declares MIT; the separate official CORNERSTONE process repository has no GitHub SPDX license metadata in the inspected repository metadata, and its SOI220P DRC script is explicitly marked proprietary and pre-DRC. The full DRC is stated to be performed by the CORNERSTONE team. These are material limitations.

**No foundry-qualified DRC/LVS acceptance is claimed.** The first EIS demo must use an independently authored, openly licensed EIS geometry/connectivity check suite for its declared public design contract, unless a clearly licensed and usable PDK rule deck is separately confirmed. That EIS check suite must not copy or redistribute the proprietary CORNERSTONE DRC script.

## 2. Scope and exclusions

In scope:
- open Conductor workflow;
- public source review and dependency pinning;
- public PDK/component package evaluation;
- a small passive MZI;
- formal graph/port/connectivity contract;
- open layout generation and GDSII/OASIS serialization;
- independent EIS checks and replayable evidence.

Explicitly excluded:
- Tian PIC, PTC, KKA, Tian physics lifting and VLPI lowering;
- proprietary foundry materials, restricted models or restricted rule decks;
- private tokens, private services, paid simulation or subscription-only editor features;
- foundry submission, tapeout, fabrication or physical measurement.

## 3. Candidate comparison

| Candidate | Public source and licensing evidence | Component / model coverage | Verification evidence | Assessment |
|---|---|---|---|---|
| CORNERSTONE `gdsfactory/cspdk`, `cspdk.si220` | Public GitHub repository; repository declares MIT license. Exact source revision inspected: `551db9b7802e3a2302d80ddda9d5ef1524f6119c`. This license is evidence for the cspdk software repository, not blanket permission for all upstream process data or foundry rule decks. | SOI 220 nm variants; strip/rib; MMI 1×2 and 2×2 cells; MZI cells; SAX optical models; public MZI and sample-project examples. | Public tests and CI for code, DRC, LVS and PEX are present. Important limitations: DRC workflow delegates to a public workflow but passes `GFP_API_KEY`; LVS tests require private `GFLVS_TOKEN` and explicitly skip when unavailable; package depends on `gdsfactoryplus`. Not all of this is an open, no-secret, no-subscription EIS path. | **Primary candidate for engineering evaluation** because the passive MZI maps directly to an existing public example. Qualification still blocked on process-data/license scope and a usable independent headless verification route. |
| CORNERSTONE official `cornerstone-uos/cornerstone-pdk` | Public repository; inspected revision `8ee990c9cfe779afababc51a16a87ba64b7daee1`. GitHub metadata reports no license. Process overview files say `is_public: true`, but public visibility is not an SPDX license grant. | SOI220P process overview, layers, material stack, floorplans and component data are organized in the repo. | SOI220P `drc_rules.lydrc` exists, but its embedded header says **CORNERSTONE Proprietary**, calls itself a **pre-DRC**, and says full DRC is performed by the CORNERSTONE team. | Useful source for process metadata discovery only. Do not treat its DRC deck as open or copy it into EIS. Permission/license and verification scope require written clarification. |
| SiEPIC `SiEPIC/SiEPIC_EBeam_PDK` | Public repository; GitHub license metadata is `NOASSERTION`; no root `LICENSE` file was found at the inspected path. Its Python package metadata has an MIT license classifier, but that alone does not resolve the license for the full repository and its GDS/models. | Mature public component examples, GDS libraries, PCells and process-specific silicon photonics building blocks. | SiEPIC-Tools documents KLayout-based layout, netlist extraction, verification and circuit simulation. Public EBeam design rules and verification examples exist. EIS's earlier local import smoke test found the installed package missing `EBeam.lyt`; that specific packaging issue remains a known integration blocker. | Strong alternate candidate if the license is clarified and the headless KLayout/SiEPIC import/version smoke test is repaired. Not selected for this first target yet. |
| Generic GDSFactory technology | Public software foundation; not a foundry process PDK. | Useful generic components and design abstractions, but not foundry-specific process validation. | Good for software/control-flow tests; cannot stand in for process-specific DRC or foundry acceptance. | Use as a control/reference only, not as the selected physical PDK. |

## 4. Source evidence and precise caveats

### 4.1 CORNERSTONE software PDK

Canonical sources:
- https://github.com/gdsfactory/cspdk
- https://gdsfactory.github.io/cspdk/
- https://gdsfactory.github.io/cspdk/notebooks/30_mzi/
- https://gdsfactory.github.io/cspdk/cells_si220/

Inspected source revision: `551db9b7802e3a2302d80ddda9d5ef1524f6119c`.

Evidence:
- GitHub repository metadata reports public repository and MIT license.
- `cspdk.si220` documents SOI 220 nm strip and rib variants.
- The MZI notebook builds a Si220 MZI, extracts the circuit from layout, and uses SAX component models to calculate output powers. Its example checks that total output power remains within the documented numerical bounds over the selected wavelength sweep.
- The Si220 cell documentation includes `mmi1x2`, `mmi2x2` and MZI constructors.
- A public sample project documents generation of a GDS file and tests using `uv run python -m mycspdk` and `uv run python -m pytest -q`.

Limitations:
- `pyproject.toml` includes `gdsfactoryplus` as a dependency. The sample documentation identifies certain editor and advanced automation features as subscription-dependent. EIS must establish which exact required steps run without a paid entitlement before accepting the stack.
- DRC workflow references a public reusable workflow but supplies `GFP_API_KEY`. Do not assume a fork or EIS runner can execute that service without a secret or paid account.
- LVS workflow requires private `GFLVS_TOKEN`; its own workflow says tests are skipped without that token. It is not an available open verification path for EIS as currently observed.
- The existence of upstream DRC/LVS workflows is not proof that EIS can run them.

### 4.2 CORNERSTONE official process repository

Canonical source:
- https://github.com/cornerstone-uos/cornerstone-pdk

Inspected source revision: `8ee990c9cfe779afababc51a16a87ba64b7daee1`.

The official repository README describes process folders, layer maps, material data, component GDS, floorplans, DRC rules and validation. The SOI220P process overview includes layer identifiers, design-rule values and layer-stack dimensions. However:
- GitHub repository metadata did not report an SPDX license.
- `SOI220P/drc_rules.lydrc` includes the comment `#CORNERSTONE Proprietary`.
- The same file describes itself as a pre-DRC and says full DRC is performed by CORNERSTONE Team.

Therefore EIS must not treat this deck as an open DRC checker, copy it into this repository, or claim full foundry DRC from it.

### 4.3 SiEPIC EBeam alternate

Canonical sources:
- https://github.com/SiEPIC/SiEPIC_EBeam_PDK
- https://github.com/SiEPIC/SiEPIC-Tools

GitHub metadata for the PDK reports license `NOASSERTION`. The KLayout package metadata labels the Python package MIT, but a complete license file for the entire PDK repository was not found at the inspected root path. The repository includes useful component and verification examples; SiEPIC-Tools documents layout scanning, waveguide/device/pin discovery, connection checks, netlist extraction and circuit simulation. The EIS integration issue concerning missing `EBeam.lyt` remains unresolved.

Before selection, obtain an authoritative license clarification and complete a clean headless install/import/DRC/netlist extraction test using pinned versions.

## 5. Qualification gates before calling the PDK qualified

1. **License scope:** establish license/permission for cspdk source code, process-specific parameters, component geometry/GDS, compact models, examples and any DRC/LVS rules independently.
2. **No paid dependency:** prove the selected generation and verification path runs without GDSFactory+ subscription-only features, private service tokens or paid simulation.
3. **Pinned source:** pin cspdk package version and immutable source commit; record Python, gdsfactory, KLayout, SAX and serializer versions.
4. **Independent headless geometry checks:** author EIS-owned KLayout checks for grid, minimum feature/space where the EIS contract is authorized to encode them, layer allowlist, geometry validity, boundary/floorplan and no forbidden layers. Do not use or redistribute the proprietary CORNERSTONE pre-DRC deck.
5. **Connectivity/netlist:** extract a netlist from generated layout and compare it against the formal PIC graph; reject dangling, missing, duplicated or incompatible ports.
6. **Optical model check:** run the selected open SAX models only after the no-paid dependency gate; record model source, version, domain, assumptions and simulation output. This is model-based simulation, not measurement.
7. **Negative fixtures:** deliberately introduce a spacing/width violation, wrong layer, disconnected arm, wrong port direction, missing MMI, path-length mismatch and stale PDK revision. Each must be rejected or explicitly inconclusive.
8. **Serialization and replay:** generate GDSII first; generate OASIS if the pinned serializer supports it. Reopen the file, compare normalized geometry/netlist digests and reproduce verdict IDs.
9. **Human review:** HOTL accepts the PDK scope and evidence package before any foundry-facing use.

## 6. First PIC contract: passive Si220 MZI

Functional topology:

```text
                    ┌──── upper arm ─────┐
Input ──> 1×2 MMI ──┤                    ├──> 2×2 MMI ──> Output 1
                    └──── lower arm ─────┘                 └─> Output 2
                         ΔL = 100 µm
```

Initial design intent:
- platform candidate: CORNERSTONE `cspdk.si220`;
- optical band: C-band, with the example sweep documented around 1530–1570 nm;
- polarization/model domain: use only the domain actually declared by the pinned cells/models; do not infer unsupported modes;
- components: one 1×2 MMI, two routed arms, one 2×2 MMI;
- path-length offset: 100 µm as a reproducible initial parameter, subject to the pinned example's actual implementation;
- no heater/electrical control in the first passive milestone;
- ports: input `o1`, outputs `o2` and `o3`;
- output artifact: GDSII first, OASIS optional after deterministic round-trip testing.

The design must be reconstructed from the EIS formal contract and pinned PDK cell definitions. Do not simply copy a generated GDS from an upstream example and call that Conductor lowering.

## 7. What “fully checkable” means for this milestone

The first PIC can be fully checked **against the declared EIS open digital contract** only after all of the following are implemented and pass:
- Lean graph, port, connectivity, path and parameter invariants;
- deterministic abstract-to-PDK component mapping;
- independent open headless geometry checks;
- layout-to-netlist consistency;
- model-backed circuit simulation within the documented model domain, if the dependency gate passes;
- positive and negative test fixtures;
- source/tool/artifact hashes and replay.

This does **not** mean full CORNERSTONE foundry DRC, foundry approval, optical measurement, yield or fabrication readiness. Those remain separate and currently unavailable gates.

## 8. Decision status

- First PIC functional target: **SELECTED — passive MZI**.
- First PDK candidate: **SELECTED FOR EVALUATION — CORNERSTONE cspdk.si220**.
- PDK qualification: **INCONCLUSIVE / OPEN**.
- Open, no-paid, headless DRC/LVS path: **NOT YET ESTABLISHED**.
- Foundry DRC or fabrication authorization: **NOT GRANTED**.
- Tian PIC / PTC / KKA integration: **DEFERRED**.

The next engineering work is to build the EIS-owned open verification slice and validate the exact cspdk dependency path without private tokens, paid services or proprietary rule decks.
