# EIS Optical Nonlinearity Contracts 001 — Acceptance Gates

**Current gate:** G0 — source identity and mathematical separation  
**Status:** Draft; awaiting independent source review.  
**No Lean typecheck or physical validation is claimed by this gate.**

## G0 — Source identity and separation

### Required checks

- [x] Record WO2022016918A1 as the coherent-reference, phase-shifting, optical-interference activation disclosure.
- [x] Record the Stanford activation family separately as WO2019217836A1 / US20210116781A1 / US11460753B2.
- [x] Attribute the tapped-power/O-E/O activation equation to the Stanford family, not WO2022016918A1.
- [x] Record Tian et al. 2025 KKA as a third and distinct research architecture.
- [x] Define separate proposed Lean namespaces.
- [x] State that shared use of interference/MZI does not establish equivalence, anticipation, derivation or legal dependence.
- [ ] Independent reviewer checks source identities, priority/publication dates and inventor/assignee metadata against primary patent records.
- [ ] Exact WO2022016918A1 transfer matrix, port ordering and intensity equations transcribed from the publication/PDF.
- [ ] Stanford Eq. (8), Eq. (9), symbol definitions and simplifying assumptions transcribed and cross-checked.
- [ ] KKA equation and amplitude/phase-coupling assumptions traced to exact paper sections/equations.
- [ ] Source-to-feature matrix separates independent-claim language from optional embodiments and paper descriptions.

### G0 exit criteria

G0 may be marked PASS only when:
1. every source has a stable publication identifier and source URL;
2. every equation proposed for formalization has an exact source location and independently checked transcription;
3. every parameter and assumption has a source or an explicit EIS modelling designation;
4. no equation or device architecture is attributed to the wrong patent family;
5. a reviewer confirms that the three contracts remain separate.

Until then, source identities are recorded, but G0 is **INCOMPLETE**.

## G1 — Patent WO2022016918 mathematical contract

Deliverables:
- source-exact field and phase conventions;
- verified transfer-matrix model;
- explicit coherent-reference assumptions;
- output field and intensity expressions;
- energy/power normalization conventions;
- Lean definitions and kernel-checked properties.

Do not claim G1 from an MZI textbook model unless the mapping to the patent's actual transfer matrix is explicit.

## G2 — Stanford WO2019217836 mathematical contract

Deliverables:
- explicit optical tap fraction and power normalization;
- photodetector responsivity and O/E conversion model;
- amplifier/conditioner transfer function and bias;
- time-delay and phase-shifter relation;
- exact Eq. (8) transcription and symbol mapping;
- scale, zero, boundedness and zero-gain/linear-limit properties where assumptions justify them;
- nonlinearity theorem with explicit non-degenerate parameter conditions.

Do not hide O/E/O operations in a purely optical primitive. Model omitted saturation, bandwidth, noise and delay as explicit exclusions or parameters.

## G3 — KKA scalar and coupling contract

Deliverables:
- full coherent intensity and balanced-detection cross-term definitions;
- symmetry and Cauchy–Schwarz bound;
- exact equality characterization, including zero-field cases;
- a physically meaningful amplitude/phase field-generation model;
- a Kramers–Kronig relation stated with causal/spectral assumptions;
- conditional nonlinearity result for the composed input-to-output mapping.

A record containing only `Monotone θ` is not accepted as a Kramers–Kronig model.

## G4 — KKA tensor/RFF refinement

Coordinate with PR #187; do not duplicate or silently replace its scope.

Deliverables:
- exact PyTorch operator and SI-2 correspondence;
- tensor axes, broadcasting and reduction;
- Q/K/V dimensions through both interference stages;
- intermediate representation (real detector signal, complex optical field, or explicit re-encoding);
- head merge;
- approximation target, assumptions, metric and error bounds.

No row-wise SoftMax or other normalization is to be introduced unless supported by the source or explicitly labelled as a separate EIS model.

## G5 — Physical refinement and tape-out readiness

Only after mathematical and tensor contracts are accepted:
- map formal parameters to PDK/device parameters;
- define a typed netlist primitive for each approved contract;
- bind each primitive to Lean contract revision and source evidence;
- perform independent simulation and extracted-layout checks;
- establish measured tolerances, calibration and environmental limits;
- include full optical, electrical, control and data-movement energy boundaries.

Lean correctness is not device correctness. Simulation is not measurement. A passing DRC is not functional equivalence. No GDS/OASIS or fabrication action is authorized by this artifact.

## Concretizer / Conductor boundary

**Concretizer** owns source-to-model lifting, Lean constraints and proofs, deterministic lowering, PDK mapping and physical refinement.

**Conductor** owns task assignment, identity, authorization, provenance, artifact custody, replay, evidence checks and lifecycle verdicts.

Conductor does not invent physical correctness. Concretizer does not grant itself authority to accept or release its own result. Human authority remains responsible for acceptance and release.

## Evidence record minimum

Every future gate receipt should bind:
- contract ID and revision;
- source publication IDs and exact source locations;
- source document hashes where available;
- Lean toolchain and dependency lock;
- exact commit SHA;
- theorem/definition identifiers;
- assumptions and exclusions;
- executed command and exit status;
- artifact hashes;
- independent reviewer identity and review outcome;
- explicit UNKNOWN/BLOCKED items.

No silent defaults. Unknown values remain unknown, not zero.
