# EIS-VLPI-ERROR-CERTIFICATE-001

**Status:** DESIGN DRAFT v0.1  
**Workstream:** VLPI–VLSI formal contracts and physical-evidence qualification  
**Branch:** `research/eis-vlpi-error-certificate-001`  
**Dependency:** Issue #117 logical token-identity / per-stream uniqueness acceptance gate  
**Next milestone:** `EIS-VLPI-ERROR-COMPOSITION-001`

## 1. Decision

The first explicitly budgeted VLPI error-formalization milestone is a reusable **component-level certificate contract and deterministic checker**.

This milestone is deliberately smaller than a device proof. It establishes the contract by which a bounded component transformation, its claimed error envelope, its operating domain, and its supporting qualification evidence can be identified and checked.

It does not select an MZI, microring, interferometer topology, material stack, foundry, or device geometry. It does not authorize simulation, physical design, fabrication, paid compute, or measurement.

## 2. Objective

Define a versioned certificate for a component transformation

`f : X × P → Y`

over a declared operating domain `D ⊆ X × P`, with an output metric `dY` and claimed error envelope `ε`.

The intended bounded-error statement is:

`dY(y_physical, f(x,p)) ≤ ε`

for inputs and parameters within the certificate's stated domain and validity conditions.

The statement is **conditional**. A certificate may be consumed as a qualified bound only when its referenced evidence has passed the separately governed qualification process and the run-time configuration matches the certificate's validity conditions.

A Lean theorem must not silently convert a certificate field, JSON value, or worker assertion into proof that a physical device satisfies the bound.

## 3. Certificate payload — minimum contract

The v0.1 certificate payload shall identify:

| Field | Required meaning |
|---|---|
| `certificate_id`, `schema_version` | Stable identity and versioned serialization contract |
| `component_contract_id`, `component_contract_version` | Exact transformation contract being bounded |
| `model_id`, `model_version` | Reference transfer model and version |
| `input_domain`, `parameter_domain` | Explicit validity region, with units and coordinate conventions |
| `output_metric` | Named metric, units, and comparison convention |
| `error_bound` | Non-negative `ε`, units, and whether it is absolute, relative, or metric-specific |
| `reference_planes` | Named input/output physical reference planes |
| `calibration_record_ref` | Immutable calibration record identity and digest |
| `config_epoch` | Configuration epoch to which calibration and certificate apply |
| `alignment_envelope_ref` | Versioned physical alignment/operating-envelope record |
| `qualification_evidence_refs` | Evidence IDs, artifact digests, method/tool versions, and evidence classifications |
| `validity_conditions` | Temperature, wavelength, power, bias, polarization, settling, and other applicable conditions; no invented defaults |
| `uncertainty_model` | Declared uncertainty sources, combination rule, and exclusions |
| `issuer`, `created_at`, `supersedes` | Provenance and controlled revision history |

Unknown or inapplicable physical conditions must be represented explicitly as unresolved/not-applicable with rationale; they must not be silently omitted where they affect validity.

The schema must reject unitless numeric bounds, invalid digests, unsupported schema versions, missing evidence identity, and internally inconsistent epoch/calibration references.

## 4. Lean boundary and proof obligations

The Lean layer should formalize only the mathematical contract and the validity of the certificate's internal structure.

### 4.1 Candidate definitions

The first implementation should define small, technology-neutral structures equivalent to:

- `OperatingDomain`: typed bounds and units for inputs and parameters;
- `TransferContract`: model identity, input/output spaces, and output metric;
- `ErrorEnvelope`: a non-negative bound with an explicit metric and unit;
- `CalibrationIdentity`: calibration record digest and `configEpoch`;
- `QualificationRef`: identity of externally qualified evidence;
- `ComponentCertificate`: the preceding identities and validity conditions;
- `CertificateCheck`: deterministic structural and mathematical consistency result.

Names and serialization may be refined during implementation; this document does not prescribe a final Lean API.

### 4.2 Minimum theorem/checker obligations

1. **Well-formedness:** certificate identity, version, domains, metric, units, and bound are internally consistent.
2. **Non-negativity:** the error envelope is non-negative in its declared metric.
3. **Domain discipline:** a certificate is not applicable outside its declared operating domain.
4. **Epoch binding:** the calibration record and alignment-envelope identity are bound to the same `configEpoch` as the operation.
5. **Evidence-reference integrity:** evidence identity and digest fields are present and internally consistent; evidence authenticity/qualification is not inferred from their presence.
6. **Conditional soundness statement:** any theorem applying the error bound states the qualification and operating-domain premises explicitly.
7. **Fail-closed behavior:** missing, stale, mismatched, or unresolved required premises yield non-acceptance (INCONCLUSIVE or REJECT according to the contract), never a silent pass.

No `sorry`, new unchecked axiom, or hidden physical premise is permitted. Any proof using an externally supplied qualification premise must name it as a premise and preserve that boundary in theorem names and documentation.

### 4.3 What Lean does not prove here

Lean does not establish Maxwell-equation fidelity, fabrication tolerance, device yield, calibration truth, phase stability, optical timing, detector performance, or that a measured error envelope remains valid outside its qualified domain.

A certificate checker can verify the structure and mathematical consistency of a supplied certificate. It cannot establish the truth of the physical evidence merely by parsing the evidence record.

## 5. Connection to the asynchronous VLPI–VLSI interface

This certificate is the physical-evidence contract associated with a logical operation. It does not replace the asynchronous protocol contract.

The bridge record shall bind the following identities:

- `operation_id` and typed A/B token identities;
- `configEpoch`;
- `calibration_record_ref`;
- `alignment_envelope_ref`;
- `error_certificate_ref` and certificate version/digest;
- component-contract identity/version;
- validity-domain membership and evidence qualification status.

### 5.1 Acceptance rule

An operation may use a component certificate only if:

1. the operation's `configEpoch` matches the certificate's calibration record and alignment envelope;
2. the certificate identifies the exact component contract/version used;
3. the operation's declared input/parameter conditions lie inside the certificate's qualified domain;
4. the referenced evidence is available, digest-bound, and has passed the external qualification gate;
5. no invalidation/recalibration event has superseded the referenced calibration or envelope.

A mismatch is not repaired by changing the epoch label after the fact. Recalibration creates a new immutable calibration identity and a new epoch binding.

### 5.2 Preserve the two-contract separation

**Logical protocol contract:** token identity, per-stream uniqueness, exact inventory conservation, A/B pairing, finite-buffer capacity, backpressure, ordering, cancellation/reset and conditional progress.

**Physical qualification contract:** calibration, alignment, operating domain, transfer-model validity, error envelope, detector/readout conditions and evidence qualification.

Lean may prove that a logical operation references the correct versioned physical certificate and that the bridge's conditional obligations are respected. It does not prove that the optical device physically met the envelope.

The protocol's identity/conservation proofs must remain independent of any chosen photonic topology.

### 5.3 Phase and timing

Physical alignment characterization shall preserve `ΔL` and `Δφ` as explicit measured/derived parameters. A conversion to `Δt` is permitted only when a validated group-velocity/model premise is identified. The asynchronous protocol's logical ordering or epoch theorem is not a measurement of optical propagation delay.

The detector convention used by the relevant EIS optical contract remains `Y = 2R Re(AB*)`; this certificate work must not redefine it.

## 6. First implementation sequence

The sequence is intentionally gated:

1. **Close Issue #117's logical identity gate:** obtain a matching Lean 4.36.0 CI pass for the ordered inventory and per-stream uniqueness/reachability obligations. A prior isolated build pass is not enough if the final uniqueness theorem is not included.
2. **Freeze the certificate vocabulary:** agree on units, metric, domain, reference planes, calibration identity, epoch and evidence status.
3. **Implement a small Lean contract:** definitions and structural consistency theorems only; keep physical qualification as explicit external premises.
4. **Add deterministic certificate fixtures/checker:** valid, missing-evidence, stale-epoch, unit mismatch, out-of-domain, malformed digest and superseded-calibration cases.
5. **Connect the asynchronous bridge:** only after Step 1 is green, add the typed certificate/calibration references to the protocol model and prove epoch/reference consistency without claiming physical timing.
6. **Review independently:** inspect assumptions, theorem axioms, fixture coverage and fail-closed semantics before calling the milestone formally checked.

No device-specific transfer model is selected in this milestone.

## 7. Acceptance criteria

The milestone is complete only when all of the following are true:

- A versioned, technology-neutral certificate schema exists.
- A Lean 4.36.0 project compiles the component certificate contract.
- The checker rejects malformed, stale, mismatched and out-of-domain certificates.
- The Lean axiom audit contains no `sorryAx` or unapproved axiom.
- The theorem boundary distinguishes internal certificate consistency from external physical qualification.
- The asynchronous bridge binds operation, token identities, `configEpoch`, calibration, alignment and certificate references.
- Tests demonstrate that an epoch mismatch or missing qualification cannot pass.
- CI evidence is attached to the exact source commit.
- The milestone reports formal verification of the contract/checker only—not physical device qualification.

## 8. Explicit exclusions and non-authorization

This design draft authorizes no:
- paid Tidy3D/FlexCompute or other simulation;
- GPU execution or workload benchmarking;
- foundry/PDK access or proprietary model ingestion;
- topology or device selection;
- physical layout, fabrication, or measurement;
- claim of measured error, accuracy, phase stability, timing, energy, or performance.

All physical values remain UNKNOWN, SOURCE_REPORTED, ASSUMED, DERIVED, SIMULATED or MEASURED only when their evidence warrants that classification.

## 9. Next milestone: EIS-VLPI-ERROR-COMPOSITION-001

After the component certificate contract and checker are accepted, the next milestone composes qualified component bounds across a system.

Composition must not assume independent errors or blindly add every `ε`. It must account for transfer sensitivity, phase/amplitude coupling, correlations, shared calibration, detector behavior, and operating-domain compatibility. A simple serial Lipschitz bound may be used as an explicitly limited first example, not as the universal VLPI composition rule.

The composition milestone consumes versioned component certificates; it does not broaden or retroactively strengthen their physical qualification.

---

**Decision recorded:** component-level certificate contract/checker first; system-level composition second. The asynchronous interface carries immutable, epoch-bound references to qualified physical evidence while preserving the logical/physical contract boundary.
