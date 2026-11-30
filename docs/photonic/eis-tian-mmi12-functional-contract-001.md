# EIS Tian-Derived SOI 1×2 MMI Functional Contract

**Deliverable:** EIS-TIAN-MMI12-FUNCTIONAL-CONTRACT-001  
**Revision:** 0.1.0  
**Status:** Draft  
**Reference architecture:** Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX 6, 45 (2025), DOI: 10.1186/s43074-025-00182-7.

## Purpose

Specify the functional role and currently justified requirements for an EIS SOI 1×2 multimode-interference (MMI) splitter intended for a Tian-derived interferometric cell. This document deliberately leaves numerical acceptance limits undefined where the system error budget, source recovery, or foundry process envelope has not yet established them.

## Device context

- Function: provide two coherent optical output channels from one guided input.
- Nominal evaluation wavelength: 1.55 µm (EIS exploratory design condition, not asserted here as a complete Tian operating-band specification).
- Candidate SOI core cross-section: 0.45 µm width × 0.22 µm silicon thickness (source-reported Tian waveguide cross-section used as a starting reference; not an assertion of Tian MMI body geometry).
- The nominal 50:50 power division is a functional target for the interferometric splitter role, not a recovered measured tolerance.

## Requirements

| ID | Requirement | Current target | Status |
|---|---|---|---|
| R01 | Two usable optical output ports | Two guided output channels | Required |
| R02 | Nominal power division | 50:50 functional target | Functional target |
| R03 | Excess insertion loss | Undefined pending system optical-power budget | Threshold undefined |
| R04 | Output amplitude balance | Undefined pending KKA error allocation | Threshold undefined |
| R05 | Relative output phase | Recover source convention and derive MZI calibration requirement | Reference recovery required |
| R06 | Operating bandwidth | Undefined pending workload/wavelength requirements | Threshold undefined |
| R07 | Fabrication tolerance | Undefined pending process envelope and yield target | Threshold undefined |
| R08 | Polarization and modal integrity | Intended input/output modes must be qualified | Qualification required |

## Qualification policy

1. Do not invent numerical thresholds.
2. Do not claim equivalence to Tian without source-traceable and physical evidence.
3. Solver success alone is not qualification.
4. Keep source-reported parameters, EIS assumptions, simulations, and measurements explicitly distinguished.
5. Evaluate the MMI in its interferometric system context; split ratio alone is insufficient.

## Related analytical evidence

`EIS-TIAN-MZI-COUPLER-CALIBRATION-001` demonstrates affine correction of static splitting imbalance only in an ideal lossless two-coupler analytical model. It does not establish physical MMI acceptance limits or physical calibration performance.

## Next requirement derivation

Derive numerical component limits from:
- the Tian-derived interferometer's required transfer function;
- EIS KKA computational error allocation;
- optical power and receiver-noise budget;
- wavelength and thermal operating envelope;
- identified SOI process variation and yield assumptions.

Until those allocations exist, numerical MMI acceptance thresholds remain open.
