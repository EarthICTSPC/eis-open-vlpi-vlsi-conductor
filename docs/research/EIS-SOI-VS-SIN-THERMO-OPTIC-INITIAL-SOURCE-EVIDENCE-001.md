# EIS-SOI-VS-SIN-THERMO-OPTIC-COMPARISON-001 — Initial Source Evidence Register

**Parent assignment:** PR #199  
**Parent Pareto framework:** PR #198  
**Status:** PHASE 1 INITIAL SOURCE REVIEW — PARTIAL / INCONCLUSIVE  
**Review date:** 2027-01-01  
**No design has been simulated, fabricated, measured, or submitted to a foundry in this phase.**

## 1. Executive finding

A defensible first comparison is possible using the CORNERSTONE SOI 220 nm passive platform and SiN 300 nm platform. The official CORNERSTONE process data publicly identifies both platforms as heater-enabled and provides explicit heater and contact layers.

However, the publicly available gdsfactory `cspdk` v2.3.0 implementation does **not** provide validated, calibrated heater electro-thermal models for either platform:

- The Si220 model-source register labels the heater phase-conversion models as placeholders and says to calibrate the heater before predicting tuning power.
- The SiN300 model-source register says heaters are layout only; the wire-corner model has zero optical transmission and supplies no electrical resistance.
- The official SiN300 process YAML specifies a 220 nm TiN heater, while the gdsfactory `sin300` technology layer-stack default is 150 nm TiN. This is a material parameter discrepancy requiring resolution before either model is treated as a faithful process stack.

Therefore, **the platforms are suitable as source-grounded layout/process learning references, but not yet as validated numerical heater Pareto candidates**. The initial Pareto frontier is NOT COMPUTED.

## 2. Pinned public source snapshots

### 2.1 gdsfactory CORNERSTONE PDK

- Repository: https://github.com/gdsfactory/cspdk
- Release: `v2.3.0`
- Tag resolves to commit: `5af0b87dbc7289f2b2d157e2c40d5bf281084dd5`
- Release publication: 2026-12-14
- Repository licence: MIT, confirmed from the release-tagged `LICENSE`.
- Package version: `2.3.0`
- Python requirement: `>=3.12,<3.15`
- Release page: https://github.com/gdsfactory/cspdk/releases/tag/v2.3.0
- Licence file: https://github.com/gdsfactory/cspdk/blob/v2.3.0/LICENSE
- Package metadata: https://github.com/gdsfactory/cspdk/blob/v2.3.0/pyproject.toml

Important licence boundary: the MIT licence applies to the gdsfactory/cspdk repository software and its covered files. It must not be assumed to grant rights over third-party CORNERSTONE foundry data, measured standard-component libraries, or fabrication services.

### 2.2 Official CORNERSTONE foundry PDK data repository

- Repository: https://github.com/cornerstone-uos/cornerstone-pdk
- Observed default-branch commit: `8ee990c9cfe779afababc51a16a87ba64b7daee1`
- Commit date: 2026-12-15
- Relevant process records:
  - SOI220P: https://github.com/cornerstone-uos/cornerstone-pdk/blob/8ee990c9cfe779afababc51a16a87ba64b7daee1/SOI220P/process_overview.yaml
  - SiN300: https://github.com/cornerstone-uos/cornerstone-pdk/blob/8ee990c9cfe779afababc51a16a87ba64b7daee1/SiN300/process_overview.yaml
  - SOI220P changelog: https://github.com/cornerstone-uos/cornerstone-pdk/blob/8ee990c9cfe779afababc51a16a87ba64b7daee1/SOI220P/CHANGELOG.md
  - SiN300 changelog: https://github.com/cornerstone-uos/cornerstone-pdk/blob/8ee990c9cfe779afababc51a16a87ba64b7daee1/SiN300/CHANGELOG.md
  - Repository README: https://github.com/cornerstone-uos/cornerstone-pdk/blob/8ee990c9cfe779afababc51a16a87ba64b7daee1/README.md

The official repository API reports no recognised repository licence, and no root LICENSE was identified in the inspected root listing. Its README says the complete platform material (component GDS, material data and DRC rules) is available through the Wave Photonics PDK Management Platform and CORNERSTONE website. **Public visibility is not proof of an open-source reuse licence.** Before redistribution, forking process data, or using it commercially, obtain and record the governing licence/access terms from CORNERSTONE/Wave Photonics.

The official repository README identifies SOI 220 nm passive and SiN 300 nm as currently offered MPW platforms at the observed revision.

## 3. Official process facts — source-reported, not independently measured by EIS

| Parameter | CORNERSTONE SOI220P | CORNERSTONE SiN300 |
|---|---:|---:|
| Core material | Si | SiN |
| Core thickness | 0.22 µm ± 0.02 µm | 0.30 µm ± 0.015 µm |
| Buried oxide | 2.0 µm | 3.0 µm |
| Top oxide cladding | 1.0 µm ± 0.1 µm | 2.0 µm ± 0.2 µm |
| Waveguide structure | Strip and rib | Fully etched SiN |
| Heater filament material | TiN | TiN |
| Official heater thickness | 0.22 µm ± 0.01 µm | 0.22 µm ± 0.01 µm |
| Contact/routing material | Al | Al |
| Official contact thickness | 0.22 µm ± 0.01 µm | 0.22 µm ± 0.01 µm |
| Heater layer | GDS 39/0 | GDS 39/0 |
| Contact layer | GDS 41/0 | GDS 41/0 |
| Heater filament min feature | 0.6 µm | 0.6 µm |
| Heater/contact min gap | 5.0 µm | 5.0 µm |
| Process record says heaters included | Yes | Yes |

The SOI record also specifies a 100 nm rib slab. The SiN record specifies full SiN etch to BOX for the waveguide. These are not geometrically equivalent cross-sections and must not be treated as such in the same-geometry diagnostic without clearly stating the limitations.

The official YAML values above are source-reported process specifications. They are not a measurement of a fabricated sample and do not establish heater resistance, temperature rise, thermal conductance, phase efficiency, settling time, or device accuracy.

## 4. PDK implementation findings at gdsfactory/cspdk v2.3.0

### 4.1 Platform availability

The v2.3.0 release describes:
- `cspdk.si220`: SOI 220 nm, strip and rib, C/O band, heaters listed.
- `cspdk.sin300`: SiN 300 nm, strip, C/O band, heaters listed.

The package includes SAX optical circuit models for its optical cells. This must not be confused with electro-thermal modelling of a heater.

### 4.2 Silicon heater model limitations

Source register:
https://github.com/gdsfactory/cspdk/blob/v2.3.0/cspdk/si220/model_sources.md

The source register explicitly classifies `straight_heater_metal` and `straight_heater_meander` as **Placeholder** models. Their voltage-to-phase conversion is described as illustrative, and the documentation says to calibrate the heater before predicting tuning power. The `heater` cell is also a placeholder ideal link between pads and does not provide electrical resistance.

The silicon PDK therefore provides useful heater layout constructs, but the current documented model is not a foundry-calibrated heater power or phase-response model.

### 4.3 SiN heater model limitations

Source register:
https://github.com/gdsfactory/cspdk/blob/v2.3.0/cspdk/sin300/model_sources.md

The SiN300 register says heaters and photodiodes are **layout only**. Its `wire_corner` placeholder returns zero optical transmission and supplies no electrical resistance.

The SiN technology definition includes a TiN heater layer and a heater-metal cross-section helper, but the inspected SiN cell directory does not expose a corresponding calibrated heater phase-shifter model. This distinction matters: the process supports heater fabrication, while the software model does not yet establish heater performance.

### 4.4 Critical TiN thickness discrepancy

Official CORNERSTONE SiN300 process YAML:
- TiN heater thickness: 0.22 µm ± 0.01 µm.

gdsfactory/cspdk v2.3.0 `cspdk/sin300/tech.py`:
- `get_layer_stack(... thickness_heater=150 * nm ...)`
- Comment describes the stack as an approximation of MPW 14.

These values differ by 70 nm. The official SOI220P process YAML also reports 0.22 µm ± 0.01 µm TiN. Do not silently select either value. Record the official YAML as the source-reported process parameter and the 150 nm software value as a conflicting software approximation pending clarification from the PDK maintainer/foundry.

This is an immediate G1 model-provenance blocker for a process-faithful thermal comparison.

### 4.5 Release migration issue

The v2.3.0 release notes say:
- Si220 heater pads now extract as separate nets.
- Si220 and SiN300 heater contacts have updated vertical positions in the layer stacks.

Any layout or netlist exercise must pin v2.3.0 and explicitly check electrical connectivity. Do not reuse old heater netlists or assume pad connectivity from earlier versions.

## 5. Physics baseline — what is established and what is not

The basic thermo-optic relation is:

\[
\Delta\phi = \frac{2\pi L}{\lambda}\frac{\partial n_{\mathrm{eff}}}{\partial T}\Delta T_{\mathrm{wg}}.
\]

Joule heating gives:

\[
P=I^2R_h.
\]

These equations are source-supported physical relationships. They do not provide a numerical phase shift or power until the effective thermo-optic coefficient, waveguide temperature rise, heater resistance, heat-flow geometry, and operating conditions are supplied.

A silicon phase-shifter review reports a bulk silicon thermo-optic coefficient of approximately \(1.87\times10^{-4}\,\mathrm{K}^{-1}\) at 1550 nm and describes the effective-index phase-shift relation:
https://www.mdpi.com/2072-666X/13/9/1509

A SiN-specific thermo-optic phase-tuner paper derives the same effective-index/temperature relation and explicitly models Joule heating and heat conduction:
https://www.mdpi.com/2304-6732/8/11/496

The comparison must use effective modal response and thermal transfer, not simply compare two bulk material coefficients. The core material, cladding, mode overlap, waveguide cross-section, heater spacing, heater metal, oxide thickness, substrate and thermal boundary conditions all contribute.

## 6. Initial evidence matrix

| Claim | Status | Evidence / limitation |
|---|---|---|
| Both CORNERSTONE process records include heater layers | SOURCE_REPORTED | Official SOI220P and SiN300 process YAML |
| SOI220P uses a 220 nm Si core | SOURCE_REPORTED | Official process YAML |
| SiN300 uses a 300 nm SiN core | SOURCE_REPORTED | Official process YAML |
| Both official process YAMLs specify 220 nm TiN heater film | SOURCE_REPORTED | Official process YAML |
| cspdk v2.3.0 lists heaters for both platforms | SOURCE_REPORTED | Release documentation |
| Si220 phase/power heater model is calibrated | NOT ESTABLISHED | Model source calls it placeholder |
| SiN300 phase/power heater model is calibrated | NOT ESTABLISHED | Heater models are layout-only |
| cspdk SiN layer stack matches official TiN thickness | CONFLICT | 150 nm software default vs 220 nm official YAML |
| Either platform has known Pπ from these files | UNKNOWN | No calibrated heater resistance/thermal transfer |
| Either platform has known settling time from these files | UNKNOWN | No calibrated thermal transient model |
| A numerical Pareto frontier can be computed now | NO | Critical physical parameters are missing/conflicting |

## 7. Immediate next work items

1. Ask CORNERSTONE/Wave Photonics to clarify the SiN300 TiN heater thickness discrepancy and confirm whether the cspdk v2.3.0 software stack is intended as a process-accurate model or a layout approximation.
2. Obtain written licence/access clarification for the official CORNERSTONE process data and standard-component references before copying or redistributing them.
3. Inspect and pin the official component libraries and model source documents for SOI220P and SiN300, including their revisions and measured-data scope.
4. Build an EIS heater-parameter schema with symbolic fields for heater resistance, heater-to-waveguide thermal impedance, thermal time constant, effective thermo-optic coefficient, phase efficiency, insertion loss, drift and crosstalk.
5. Build layout-only matched MZI skeletons on both platforms, but do not claim electro-thermal equivalence or calculate Pπ until the model inputs are supported.
6. Seek an independent review of the source reconciliation before proceeding to numerical simulation.

## 8. Disposition

**G0 — PARTIAL:** public repository and release identities pinned; foundry-data licence/access rights remain unresolved.

**G1 — BLOCKED:** the SiN heater thickness discrepancy and missing calibrated heater models prevent a process-faithful numerical model.

**G2 — PARTIAL:** governing physical equations identified; platform-specific thermal and modal parameters remain incomplete.

**G3 — NOT RUN:** no equivalent MZI implementation has been demonstrated.

**G4 — NOT RUN:** no computational reproduction performed.

**G5 — NOT RUN:** no independent reviewer engaged.

**G6 — INCONCLUSIVE / NOT READY FOR PLATFORM SELECTION.**

No Pareto winner is declared. No numerical Pareto frontier is computed. No physical, energy, performance, or fabrication result is claimed.

**Learning principle:** a public PDK with a heater layer is not the same thing as a validated electro-thermal heater model. Keep the layout, process, physics, model and measured-evidence layers distinct.
