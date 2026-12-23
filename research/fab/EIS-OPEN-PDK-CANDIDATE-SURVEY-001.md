# EIS Open PDK Candidate Survey and First PIC Selection

**Artifact:** EIS-OPEN-PDK-CANDIDATE-SURVEY-001  
**Version:** 0.2.0  
**Status:** Public-source research; qualification gates open  
**Date:** 2026-12-22  
**Owner:** Earth ICT, SPC  
**Parent:** EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001

## 1. Decision summary

### First PIC functional target selected

Select a **passive 1550 nm-class Mach–Zehnder interferometer (MZI)** as the first open PIC functional target:

- one splitter;
- two routed waveguide arms;
- one recombiner;
- one optical input and two optical outputs;
- no heater, electrodes, detector, laser, packaging or active-device dependency in the first increment.

Use the public SiEPIC EBeam PDK's MZI GDS examples as topology/reference fixtures, but reconstruct the design from the PDK's own cells and a versioned EIS contract. Do not merely copy an upstream GDS and call it Conductor lowering.

### PDK candidate selected for engineering evaluation

Select **SiEPIC/SiEPIC_EBeam_PDK** together with **SiEPIC/SiEPIC-Tools** as the primary open PDK/tool candidate for the first vertical slice.

This is the strongest no-paid, headless-verification candidate found in this survey:
- both repositories contain an explicit MIT `LICENSE.md`;
- the PDK source contains `EBeam.lyt`, `EBeam.lyp`, a KLayout DRC deck, and MZI GDS examples;
- SiEPIC-Tools documents KLayout-based layout, Python/script support, netlist extraction and verification;
- the PDK DRC deck is an openly available KLayout DSL script.

**Qualification remains OPEN.** The PDK DRC contains a 60 nm minimum-width check and a 70 nm spacing check, while the OpenEBL public information states 70 nm for both. That rule discrepancy must be resolved against the exact intended process/revision before claiming process-level compliance. The PDK's existence of models in Ansys/Lumerical `.ice` formats does not make those simulators open; the first milestone will not depend on proprietary simulation.

### Secondary candidate

CORNERSTONE `cspdk.si220` remains a strong secondary candidate because it has a public MIT-licensed gdsfactory package, an MZI example, MMIs and SAX models. It is not selected as the first no-paid verification route because:
- the package depends on `gdsfactoryplus`;
- the DRC workflow uses a `GFP_API_KEY`;
- LVS tests require a private `GFLVS_TOKEN` and are skipped without it;
- the separate official CORNERSTONE SOI220P DRC script is explicitly marked proprietary and pre-DRC, with full DRC performed by the CORNERSTONE team.

## 2. Scope and exclusions

In scope:
- open Conductor workflow;
- public source review and dependency pinning;
- public PDK/component package evaluation;
- a small passive MZI;
- formal graph/port/connectivity contract;
- open KLayout headless DRC and layout/netlist consistency;
- GDSII/OASIS serialization and replayable evidence.

Explicitly excluded:
- Tian PIC, PTC, KKA, Tian physics lifting and VLPI lowering;
- proprietary foundry materials, restricted models or restricted rule decks;
- private tokens, private services, paid simulation or subscription-only editor features;
- foundry submission, tapeout, fabrication or physical measurement.

## 3. Candidate comparison

| Candidate | Public source and licensing evidence | Component / model coverage | Verification evidence | Assessment |
|---|---|---|---|---|
| SiEPIC `SiEPIC_EBeam_PDK` + `SiEPIC-Tools` | Both public repositories have explicit MIT `LICENSE.md` files. PDK source revision: `41e203c440ffc8d6596623e7480e35294796545d`. Tools revision: `2fe876ae8748289b48db628aece3a6bd759de059`. | PDK includes EBeam technology file/layer properties, PCells, GDS examples including `Simple_MZI.gds` and `MZI1.gds`, optical component libraries and model files. Some model formats target Lumerical/Ansys and are excluded from the open first flow. | Public KLayout DRC macro `klayout/EBeam/drc/SiEPIC_EBeam_DRC.lydrc`; public `EBeam.lyt`; SiEPIC-Tools documents script-based layout, netlist extraction and verification. KLayout is an open-source tool. | **Primary candidate for first open engineering slice.** Headless install/DRC/netlist extraction still needs an EIS smoke test. Resolve 60 nm vs 70 nm rule discrepancy before process compliance claims. |
| CORNERSTONE `gdsfactory/cspdk`, `cspdk.si220` | Public GitHub repository; repository declares MIT license. Inspected source revision: `551db9b7802e3a2302d80ddda9d5ef1524f6119c`. This license is evidence for the cspdk software repository, not blanket permission for all upstream process data or foundry rule decks. | SOI 220 nm variants; strip/rib; MMI 1×2 and 2×2 cells; MZI cells; SAX optical models; public MZI and sample-project examples. | Public tests and CI for code, DRC, LVS and PEX are present. DRC workflow delegates to a public workflow but supplies `GFP_API_KEY`; LVS tests require private `GFLVS_TOKEN` and explicitly skip when unavailable; package depends on `gdsfactoryplus`. | **Secondary candidate.** Good model-backed MZI reference, but its no-paid/open verification route is not established. |
| CORNERSTONE official `cornerstone-uos/cornerstone-pdk` | Public repository; inspected revision `8ee990c9cfe779afababc51a16a87ba64b7daee1`. GitHub metadata reports no license. Process overview files say `is_public: true`, but public visibility is not an SPDX license grant. | SOI220P process overview, layers, material stack, floorplans and component data are organized in the repo. | SOI220P `drc_rules.lydrc` exists, but its embedded header says **CORNERSTONE Proprietary**, calls itself a **pre-DRC**, and says full DRC is performed by the CORNERSTONE team. | Useful source for process metadata discovery only. Do not treat its DRC deck as open or copy it into EIS. |
| Generic GDSFactory technology | Public software foundation; not a foundry process PDK. | Useful generic components and design abstractions, but not foundry-specific process validation. | Good for software/control-flow tests; cannot stand in for process-specific DRC or foundry acceptance. | Use as a control/reference only, not the selected physical PDK. |

## 4. Primary candidate source evidence

### 4.1 SiEPIC EBeam PDK

Canonical sources:
- https://github.com/SiEPIC/SiEPIC_EBeam_PDK
- https://github.com/SiEPIC/SiEPIC-Tools
- https://github.com/SiEPIC/SiEPIC_EBeam_PDK/blob/master/LICENSE.md
- https://github.com/SiEPIC/SiEPIC_EBeam_PDK/blob/master/klayout/EBeam/EBeam.lyt
- https://github.com/SiEPIC/SiEPIC_EBeam_PDK/blob/master/klayout/EBeam/drc/SiEPIC_EBeam_DRC.lydrc

Inspected source revisions:
- PDK: `41e203c440ffc8d6596623e7480e35294796545d`
- SiEPIC-Tools: `2fe876ae8748289b48db628aece3a6bd759de059`

Evidence:
- PDK repository has `LICENSE.md` with MIT terms.
- SiEPIC-Tools repository has `LICENSE.md` with MIT terms.
- PDK tree contains `klayout/EBeam/EBeam.lyt` and `EBeam.lyp`.
- PDK tree contains `klayout/EBeam/drc/SiEPIC_EBeam_DRC.lydrc`, a KLayout DRC DSL macro.
- PDK tree contains `Examples/Simple_MZI.gds`, `Examples/MZI1.gds`, `Examples/ebeam/MZI_ebeam_dc_te1550.gds`, and other MZI-related examples.
- SiEPIC-Tools describes an open KLayout-based design environment with both GUI and Python script-based workflows, netlist extraction and verification.

Rule discrepancy:
- The EBeam DRC macro contains a silicon width threshold of approximately 60 nm after tolerance and a silicon spacing threshold of approximately 70 nm.
- The OpenEBL information page states a 70 nm minimum feature size and spacing.
- Do not silently select one source. For the first engineering fixture, use a declared conservative EIS minimum of 70 nm for both width and spacing, while recording that this is an EIS contract choice and not a foundry-approved rule interpretation. Before any process-compliance statement, resolve the authoritative process revision/rule deck.

Known EIS integration issue:
- A previous EIS-installed-package smoke test reported `EBeam.lyt` missing.
- The inspected upstream source revision does contain `klayout/EBeam/EBeam.lyt`.
- Therefore treat this as a packaging/install-path discrepancy to test by pinning and installing from the source repository. Do not patch around it invisibly; record the exact installed file inventory and source hash.

Simulation boundary:
- Some optical model files are distributed in Lumerical/Ansys `.ice` formats. Do not use those in the open first flow unless a compatible open parser/model source is independently established.
- First-flow acceptance is geometry, connectivity, topology and reproducibility. Any EIS ideal MZI model is separately labelled DERIVED/SIMULATED and is not physical measurement or foundry correlation.

### 4.2 CORNERSTONE secondary candidate

Canonical sources:
- https://github.com/gdsfactory/cspdk
- https://gdsfactory.github.io/cspdk/notebooks/30_mzi/
- https://github.com/cornerstone-uos/cornerstone-pdk

Inspected revisions:
- gdsfactory/cspdk: `551db9b7802e3a2302d80ddda9d5ef1524f6119c`
- cornerstone-uos/cornerstone-pdk: `8ee990c9cfe779afababc51a16a87ba64b7daee1`

The cspdk package has an MIT license and documents a Si220 MZI with 1×2/2×2 MMIs, netlist extraction and SAX model simulation. However, its current package dependencies and CI service-token requirements prevent us from assuming a fully open, no-paid EIS DRC/LVS route. The official SOI220P DRC macro is explicitly proprietary and pre-DRC. Keep this candidate in the registry as secondary.

## 5. Qualification gates before calling the primary PDK qualified

1. **License scope:** record the exact MIT license files and pinned revisions for the PDK and SiEPIC-Tools; inspect embedded third-party model files and dependencies separately.
2. **Source installation:** install the pinned PDK from source in a clean, headless environment; verify `EBeam.lyt`, `EBeam.lyp`, PCells, libraries and Python modules are present.
3. **Toolchain:** pin KLayout, Python, SiEPIC-Tools and PDK revisions; prove all required steps run without private tokens or paid software.
4. **Rule reconciliation:** resolve the 60 nm/70 nm discrepancy against the exact PDK/process revision. Until resolved, EIS fixture uses a conservative 70 nm width and spacing contract and labels it EIS-imposed.
5. **Headless DRC:** run the MIT-licensed KLayout DRC macro in batch mode against the generated layout and record command, version, rule-deck hash and report.
6. **Connectivity/netlist:** extract a netlist from generated layout and compare it against the formal PIC graph; reject dangling, missing, duplicated or incompatible ports.
7. **Negative fixtures:** deliberately introduce a width/spacing violation, wrong layer, disconnected arm, wrong port direction, missing splitter/recombiner and stale PDK revision. Each must be rejected or explicitly inconclusive.
8. **Optical behavior:** optional EIS ideal MZI transfer model may check abstract interference invariants. It must not be labelled foundry model simulation, silicon correlation or measurement.
9. **Serialization and replay:** generate GDSII first; generate OASIS if the pinned serializer supports it. Reopen the file, compare normalized geometry/netlist digests and reproduce verdict IDs.
10. **Human review:** HOTL accepts the PDK scope and evidence package before any foundry-facing use.

## 6. First PIC contract: passive EBeam MZI

Functional topology:

```text
                    ┌──── upper waveguide arm ────┐
Input ──> splitter ─┤                             ├──> recombiner ──> Output 1
                    └──── lower waveguide arm ────┘                 └─> Output 2
                         ΔL = declared parameter
```

Initial design intent:
- PDK candidate: SiEPIC EBeam PDK, pinned source revision above;
- nominal wavelength: 1550 nm only if supported by the selected PDK cell/model contract;
- polarization: TE only if supported by the selected component interface;
- components: splitter, two waveguide arms, bends/routing as needed, recombiner;
- no heater/electrical control in the first passive milestone;
- one input and two output optical ports;
- topology reconstructed from PDK component contracts and the EIS formal graph;
- output artifact: GDSII first, OASIS optional after round-trip testing.

Do not assume a splitter type, cell name, port order or model domain from the example filename. Pin and inspect the exact PCells and port definitions before freezing the Lean contract.

## 7. What “fully checkable” means for this milestone

The first PIC can be fully checked **against the declared EIS open digital contract** only after all of the following are implemented and pass:
- Lean graph, port, connectivity, path and parameter invariants;
- deterministic abstract-to-PDK component mapping;
- headless KLayout DRC using the pinned, MIT-licensed PDK rule macro and explicit EIS rule reconciliation;
- layout-to-netlist consistency;
- positive and negative test fixtures;
- source/tool/artifact hashes and replay.

This does **not** mean foundry process qualification, foundry acceptance, optical measurement, yield or fabrication readiness. Those remain separate gates.

## 8. Decision status

- First PIC functional target: **SELECTED — passive MZI**.
- First PDK candidate: **SELECTED FOR EVALUATION — SiEPIC EBeam PDK + SiEPIC-Tools**.
- PDK qualification: **INCONCLUSIVE / OPEN**.
- Headless KLayout import and DRC: **SOURCE SUPPORT PRESENT; EIS SMOKE TEST PENDING**.
- Rule interpretation: **OPEN — 60 nm vs 70 nm discrepancy**.
- Open model-based optical simulation: **NOT REQUIRED FOR FIRST ACCEPTANCE**.
- Foundry DRC or fabrication authorization: **NOT GRANTED**.
- CORNERSTONE cspdk.si220: **SECONDARY CANDIDATE**.
- Tian PIC / PTC / KKA integration: **DEFERRED**.

The next engineering work is to establish the source-pinned, headless SiEPIC/KLayout install and DRC path, resolve the rule discrepancy, then build the passive MZI from PDK cells under the EIS formal contract.
