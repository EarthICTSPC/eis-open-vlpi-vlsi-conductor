# EIS-PIC101-GDS-METADATA-INSPECTION-001

**Status:** METADATA EXTRACTION PASS / PORT-SEMANTICS MAPPING UNRESOLVED  
**Scope:** Read-only parsing of one pinned fixed GDS artifact.  
**No execution:** KLayout, SiEPIC, PCells, compact models, DRC/LVS, layout generation, or optical simulation were not run.

## 1. Artifact identity

- Repository: `SiEPIC/SiEPIC_EBeam_PDK`
- Pinned commit: `363fbb52eefa8669100499ab531d3fe7befc4867`
- Path: `klayout/EBeam/gds/EBeam/ebeam_adiabatic_te1550.gds`
- Git blob SHA-1: `5c1e37b1951853f77f78a97135f7c28e4ce6c835`
- Retrieved byte count: 5,072
- Retrieval: GitHub contents API, base64 representation; decoded and parsed as GDSII records without executing the artifact.
- GDS UNITS decoded: 0.001 user units per database unit and 1e-9 metres per database unit; therefore 1 DBU = 1 nm and 1 user unit = 1 µm.

The Git blob identifier is SHA-1, not SHA-256. No SHA-256 claim is made.

## 2. Structure inventory

The file contains two structures:

1. `Adiabatic3dB_TE_FullEtch`
   - Contains the referenced coupler geometry.
   - Includes a reference text element on layer 10: `Reference: Han Yun, Proc. SPIE, http://dx.doi.org/10.1117/12.2037968`.
2. `ebeam_adiabatic_te1550`
   - Contains an SREF to `Adiabatic3dB_TE_FullEtch` at origin (0,0).
   - Contains four optical pin text labels, four short PATH elements, and a DevRec boundary.

## 3. Optical label observations

| Label | GDS coordinate (DBU) | Coordinate (µm) | Label layer / texttype |
|---|---:|---:|---:|
| opt1 | (100, 1500) | (0.100, +1.500) | 1 / 10 |
| opt2 | (100, -1500) | (0.100, -1.500) | 1 / 10 |
| opt3 | (195900, 1500) | (195.900, +1.500) | 1 / 10 |
| opt4 | (195900, -1500) | (195.900, -1.500) | 1 / 10 |

Associated short PATH elements are on layer 1, datatype 10. Their endpoint coordinates are:

- opt1: (150,1500) to (50,1500)
- opt2: (150,-1500) to (50,-1500)
- opt3: (195850,1500) to (195950,1500)
- opt4: (195850,-1500) to (195950,-1500)

The DevRec boundary is on layer 68, datatype 0, spanning x=100..195900 DBU and y=-3300..3000 DBU.

## 4. What this establishes

- The pinned GDS file is retrievable and parseable as GDSII records.
- The top-level cell name and referenced geometry cell name are directly observed.
- Four optical pin labels and their coordinates are directly observed.
- Four corresponding short pin-path elements are directly observed.
- The candidate has a four-port structural shape consistent with further evaluation as a 2×2 coupler.

## 5. What this does not establish

The GDS labels and coordinates do not independently establish:

- input/output direction or the semantic ordering of the four ports;
- optical mode, polarization, wavelength validity, or port normalization;
- a measured or simulated 3-dB coupling ratio;
- bandwidth, insertion loss, return loss, extinction, phase response, or fabrication tolerance;
- compatibility with the PIC101 abstract graph or any target foundry process.

No optical behavior is inferred from the cell name or documentation description. The GDS text labels have no explicit port-direction field. Geometric placement alone is not accepted as proof of direction.

## 6. Gate decision

**Gate 3A — fixed-GDS metadata extraction: PASS, limited to file structure and labels.**

**Gate 3B — abstract-to-physical port-semantic mapping: UNRESOLVED / NOT ACCEPTED.**

The `ebeam_adiabatic_te1550` cell remains an unverified four-port candidate. Do not promote it to a verified PIC101 component and do not replace the 2×2 requirement with the 1×2 Y-branch.

## 7. Next gate

Create a source-backed port-semantics mapping dossier using only already-pinned, text-readable source and documentation:

1. Inspect the pinned PDK declarations and SiEPIC port conventions for how `opt1`..`opt4` map to component port direction and optical type.
2. Reconcile those conventions against the GDS coordinates and short pin paths.
3. Record exact source paths, immutable revisions, and Git blob identifiers; compute SHA-256 from retrieved raw bytes in a separately reproducible integrity step.
4. Require independent review of the mapping before updating the PIC101 graph-to-PDK correspondence.

If the pinned source does not define the direction/order unambiguously, retain UNRESOLVED. Do not execute PCells or compact models, instantiate layouts, run DRC/LVS, or simulate as part of this gate. Any later execution or physical-design activity requires a separate explicit gate decision.

## 8. Evidence boundary

This report is a static metadata observation only. It is not a PDK qualification, design-rule check, optical-performance result, manufacturability assessment, foundry acceptance, fabrication authorization, or measurement.
