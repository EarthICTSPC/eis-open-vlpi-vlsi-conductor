# EIS-CONDUCTOR-HANDOFF-CONTRACT-RECONCILIATION-001

**Status:** REVIEW DRAFT / NOT ACCEPTED  
**Version:** 0.1.0  
**Date:** 2026-12-22  
**Parent:** Issue #159; PR #149 Lift/Lower interface contract  
**Inputs:** PR #148, PR #149, PR #151, PR #152, PR #153, PR #154  
**Scope:** Contract reconciliation only. No evaluator schema or runtime implementation.

## 1. Purpose and decision boundary

This document reconciles the existing workload-neutral lowering contract (PR #148), the four-object Lift/Lower interface proposal (PR #149), and the trust-boundary / machine-verdict contracts (PRs #151–#154) before the synthetic handoff evaluator is specified.

It is an adapter and conflict-resolution proposal, not a replacement for any parent contract. Existing field names remain source-contract vocabulary. The evaluator must consume an explicitly versioned normalized view and retain source-field provenance; it must not silently rename, reinterpret, or promote fields.

The four handoff objects remain:

1. `LiftPackage`
2. `EmbodimentContract`
3. `LoweringPackage`
4. `RefinementEvidencePackage`

The governing separation is:

- package lifecycle and stage are not machine verdicts;
- check outcome is not evidence class or epistemic status;
- a worker result is not an authoritative verdict;
- quarantine is an artifact-handling constraint, not a fourth machine verdict;
- HOTL authorization is separate from technical evidence and machine verdict.

This document does not authorize production integration, PDK execution, layout, DRC/LVS, simulation, paid compute, foundry access, fabrication, tapeout, measurement, release, or merge.

## 2. Field-by-field reconciliation

### 2.1 LiftPackage

| LiftPackage field / concept (PR #149) | Existing PR #148 representation | Reconciliation / evaluator treatment |
|---|---|---|
| Application specification ID and digest | `task.workload_context.workload_id`, `specification_id`, `specification_sha256`; corresponding `inputs_and_hashes` role `workload_specification` | Direct semantic mapping. Require one exact specification identity and matching digest across package, declared input and custody evidence. |
| Semantic model ID and digest; input/output domains and observable semantics | No dedicated field. May be referenced indirectly through `inputs_and_hashes` role `other`. | **Gap.** Do not overload `other` as a typed semantic-model reference. Normalized handoff view must retain a typed artifact reference and digest; source schema extension is a later decision. |
| Assumption set: stable IDs, statements, scope, provenance, evidence class | `result.assumptions[]` and `result.uncertainty[]` contain statement + epistemic tag, without stable IDs, scope or provenance | Partial only. Text equality is not identity. Require stable assumption IDs and preserve statement, scope and provenance in normalized representation. Existing PR #148 arrays are evidence inputs, not a complete assumption registry. |
| Obligation manifest: stable IDs, statements/predicates, origin, dependencies, status | `result.unresolved_obligations[]` carries obligation references; `upstream_lift_ref` binds lift task and manifest digest | Partial only. An unresolved-obligation list cannot stand in for the complete upstream manifest. Evaluator must compare the full pinned manifest to downstream dispositions and preserve origin/dependencies. |
| Formal artifacts, source/toolchain/dependency identity, proof/build logs, verifier reports | `inputs_and_hashes[]`, `custody_receipts[]`, selected equivalence checks | Partial. PR #148 does not represent the full verifier report pins required by PR #151. Use PR #153 MachineVerdict / ledger evidence as authority; do not infer kernel proof from worker status or a string reference. |
| Candidate abstractions and algorithm alternatives; no implicit winner | Not represented as a typed alternative set | **Gap.** Preserve alternatives and selection status in LiftPackage. A downstream mapping cannot silently select an unapproved alternative. |
| Explicit nonclaims | No dedicated field | **Gap.** Retain explicit nonclaims in the normalized handoff and ensure they constrain what evidence may establish. |
| Canonical package digest | `upstream_lift_ref.manifest_sha256` | Direct identity anchor, provided it is recomputed/verified from canonical bytes and bound to the exact package. |

PR #149 obligation statuses are an epistemic/formal-state vocabulary: `PROVED_KERNEL`, `PROVED_BY_CHECKED_TOOL`, `ASSUMED`, `SOURCE_REPORTED`, `MEASURED`, `UNKNOWN`, `BLOCKED`, `FAILED`. These are not check outcomes and not machine verdicts. Their permitted use is constrained in §5.

### 2.2 EmbodimentContract

| EmbodimentContract field / concept (PR #149) | Existing PR #148 representation | Reconciliation / evaluator treatment |
|---|---|---|
| Process/foundry/PDK identity and exact revision | No typed embodiment object; `authorization_gates.embodiment_binding_approved`; possible generic `inputs_and_hashes` role `other` | **Critical gap.** Approval boolean does not identify the approved embodiment. Require immutable contract ID/version/digest and exact PDK/catalog pins in the normalized handoff. Do not accept `other` alone as typed identity. |
| Component catalogue and source/model provenance | `inputs_and_hashes[]`, `workload_context.source_provenance[]` | Partial. Source provenance is workload context, not necessarily embodiment catalog provenance. Preserve separate component/catalog references and rights/custody states. |
| Port, direction, mode, wavelength/frequency and connectivity semantics | Not represented | **Gap.** Must be represented by the approved EmbodimentContract and referenced by mappings; no inference from a PDK name or component label. |
| Operating domain and parameter ranges | No dedicated field; telemetry/uncertainty cannot substitute | **Gap.** Required for applicability of mapping and approximation evidence. |
| Physical, thermal, electrical, optical, packaging and interface constraints | No typed embodiment constraint set | **Gap.** Require stable constraint IDs and domain/scope. |
| Allowed substitutions and equivalence criteria | No typed field | **Gap.** Substitutions require explicit allowlist and criteria; otherwise a changed component identity is a binding/policy violation. |
| Required verification methods and evidence classes | `equivalence_checks`, `telemetry_summary`, stage gates | Partial. These are task-result observations, not the embodiment's normative requirements. The approved contract must declare requirements before evidence is evaluated. |
| Exclusions and unresolved process/model coverage | No typed field | **Gap.** Must remain explicit; uncovered domain yields INCONCLUSIVE for claims requiring that domain. |

`embodiment_binding_approved=true` is only an authorization assertion in the legacy lowering task. It is not sufficient evidence of approval or identity. Under PRs #151–#153, the authoritative HOTL receipt must bind the exact embodiment contract digest, scope, stage, task/attempt and evidence snapshot. A worker-supplied boolean cannot authorize a transition.

### 2.3 LoweringPackage

| LoweringPackage field / concept (PR #149) | Existing PR #148 representation | Reconciliation / evaluator treatment |
|---|---|---|
| Exact upstream LiftPackage manifest digest | `task.upstream_lift_ref.manifest_sha256` | Direct mapping; compare to the actual pinned LiftPackage digest, not merely a digest-shaped string. |
| Exact EmbodimentContract ID/version/digest | No typed field | **Gap**; add to normalized handoff as a required typed reference before concrete lowering can be accepted. |
| Mapping manifest for every abstract entity/operation/port/constraint | `schedule_binding`, `outputs_and_hashes[]`, selected checks | **Major gap.** PR #148 does not contain a complete abstract-to-concrete mapping manifest. A schedule ID match is not mapping completeness. |
| Mapping disposition: EXACT / REFINEMENT / APPROXIMATION_WITH_BOUND / UNMAPPED / NOT_APPLICABLE | No equivalent enum | **Gap.** Preserve these five dispositions as the Lift/Lower contract vocabulary. Each non-mapping disposition needs scope and rationale; approximation requires the error record in §6. |
| Transformation provenance and tool versions | Artifact references and custody receipts; no complete tool identity set | Partial. Exact source commit, executable/container digest, configuration and toolchain must be bound in evidence under PR #151. |
| Concrete artifact references and content digests | `outputs_and_hashes[]` | Direct mapping for outputs; verify bytes, digest, size, role, and custody. |
| Per-obligation preservation records | `equivalence_checks`, `unresolved_obligations[]` | Partial. Existing global checks cannot establish per-obligation coverage. Require one-to-many trace from each upstream obligation to downstream obligation/check evidence. |
| Newly introduced assumptions and constraints | `result.assumptions[]`, `uncertainty[]` | Partial. Require stable IDs, origin, scope and explicit distinction between inherited and introduced assumptions. |
| Unmapped obligations and residual risks | `unresolved_obligations[]`, `uncertainty[]` | Partial. Must reference the complete upstream obligation manifest and carry disposition/reason. |
| Requested/completed stage | `task.requested_lowering_stage`, `result.completed_lowering_stage` | Direct mapping after the stage reconciliation in §3. Completed stage cannot exceed requested stage or skip prerequisites. |
| Explicit nonclaims | No dedicated field | **Gap.** Preserve in normalized handoff; do not infer physical qualification from an artifact's existence or a stage label. |

The PR #148 `result.status` values (`SUCCEEDED`, `FAILED`, `PARTIAL`, `REJECTED`, `INCONCLUSIVE`) are legacy worker/result status values. They must not be mapped directly to the PR #151–#153 machine verdict. Preserve them as diagnostic execution status only. The MachineVerdictRecord is generated by Conductor from the immutable evidence snapshot.

### 2.4 RefinementEvidencePackage

| RefinementEvidencePackage field / concept (PR #149) | Existing PR #148 representation | Reconciliation / evaluator treatment |
|---|---|---|
| Stable obligation/check ID and source contract digest | Stable obligation refs; global equivalence checks | Partial. Require a per-obligation/per-check evidence record, exact source contract digest and source statement identity. |
| Upstream statement/constraint identity | No complete per-obligation statement binding | **Gap.** Bind by stable ID plus exact statement/contract digest; ID reuse with changed statement is a binding fault. |
| Concrete artifact digest(s) | `outputs_and_hashes[]`, custody receipt expected/observed hashes | Direct/partial. Evidence must bind the exact artifacts checked. |
| Verification method and pinned toolchain/configuration | Gate/equivalence fields and custody verifier ID | Partial. PR #151 report pins govern: verifier source, executable/container, toolchain, dependencies, configuration and replay result. |
| Raw evidence artifact and custody receipt | `custody_receipts[]`, `evidence_ref` | Partial. A reference alone is not custody; exact bytes, digest, size and verifier-backed receipt are required. |
| Outcome PASS / FAIL / NOT_EVALUATED / INCONCLUSIVE | PR #148 uses PASS / FAIL / NOT_EVALUATED for stage/equivalence checks | Preserve check outcomes. `INCONCLUSIVE` is a machine verdict, not a replacement check status. NOT_EVALUATED produces an INCONCLUSIVE verdict when required. |
| Reason code and verifier identity | Custody `verifier_id`; no uniform reason code for each check | **Gap.** Require deterministic reason code, verifier identity and evidence reference per check. |
| Scope and validity domain | Not consistently represented | **Gap.** Evidence outside the obligation's domain cannot satisfy it. |
| Approximation/error-budget relationship | `equivalence_checks.error_bound`, epistemic tag, value/unit/evidence ref | Partial. Require metric, domain, assumptions, bound, evidence class, dependencies and composition record. Unknown is not zero. |

## 3. Stage-name reconciliation

The two stage vocabularies describe different dimensions. PR #149 names semantic/engineering lifecycle gates; PR #148 names lowering operations. They must not be collapsed into one enum.

| PR #148 lowering stage | PR #149 lifecycle relation | Required boundary / interpretation |
|---|---|---|
| `SCHEDULE_BINDING` | Normally after L1 Formal Lift and L2 Architecture Abstraction; may be performed before E0 embodiment approval | Binds an already defined abstract schedule/identity. It does not select hardware, topology or embodiment. G1 authorization is the legacy execution prerequisite. |
| `LAYOUT_GENERATION` | Requires E0 Embodiment Authorization and D0 Lowering Correspondence inputs; produces artifacts later checked at D1 Structural Realization | May generate only for the exact pre-approved EmbodimentContract. Layout generation itself is not D1 qualification and does not prove DRC/LVS or optical behavior. |
| `SIM_TRACE` | Relates to P0 Physical-Model Evaluation only when the applicable simulation contract and authorization permit it | Existing traces and no-cost/local checks remain subject to declared scope. Paid simulation remains prohibited in PR #148 v0.2.0. Simulation is not measurement. |
| `FAB_PACKAGE` | A packaging/handoff activity after applicable D0/D1/P0 evidence; does not equal M0 Measurement Qualification or R0 Refinement Closeout | `fab_release_approved` permits only the specifically scoped package preparation described in PR #148; it does not authorize submission, tapeout or fabrication. Quarantine and separate human authorization remain mandatory. |

PR #149 lifecycle gates remain distinct:

- L0 Application Contract
- L1 Formal Lift
- L2 Architecture Abstraction
- E0 Embodiment Authorization
- D0 Lowering Correspondence
- D1 Structural Realization
- P0 Physical-Model Evaluation
- M0 Measurement Qualification
- R0 Refinement Closeout

No stage number or name in PR #148 redefines L0–R0 or existing G1–G4. G1 and the other PR #148 authorization booleans are authorization predicates, not lifecycle stages. The mapping above is a relation, not an assertion that every task must perform every lifecycle gate. A task contract must declare the required stage prerequisites and evidence profile.

## 4. Obligation dispositions and traceability

### 4.1 Canonical disposition vocabulary

Retain PR #149's mapping dispositions:

- `EXACT`
- `REFINEMENT`
- `APPROXIMATION_WITH_BOUND`
- `UNMAPPED`
- `NOT_APPLICABLE`

Every upstream obligation must be accounted for according to an explicit multiplicity policy. One upstream obligation may map to multiple downstream obligations/checks. Duplicate IDs, orphan downstream references, statement-digest changes and silent omission are detected.

Proposed decision semantics:

| Condition | Result |
|---|---|
| Required upstream obligation omitted from a complete downstream accounting manifest | REJECT / `OBLIGATION_OMITTED` |
| Duplicate or conflicting obligation identity, origin or statement digest | REJECT / `OBLIGATION_ID_CONFLICT` |
| Downstream evidence references an obligation absent from the pinned upstream manifest | REJECT / `ORPHAN_OBLIGATION_REFERENCE` |
| Explicit `UNMAPPED` where the pinned contract requires a mapping | REJECT / `REQUIRED_MAPPING_UNMAPPED` |
| Mapping record absent and evaluator cannot determine whether it was intentionally omitted | INCONCLUSIVE / `MAPPING_EVIDENCE_MISSING` |
| `NOT_APPLICABLE` without rationale/scope or where contract forbids it | REJECT / `INVALID_NOT_APPLICABLE_DISPOSITION` |
| Valid `NOT_APPLICABLE` with rationale and contract-permitted scope | No failure by itself; retain as an explicit disposition |
| Required downstream check exists but is NOT_EVALUATED / unavailable | INCONCLUSIVE / `REQUIRED_CHECK_NOT_EVALUATED` |
| Required check FAIL or verified semantic contradiction | REJECT / `REQUIRED_CHECK_FAILED` |

### 4.2 Obligation status is not disposition

The LiftPackage obligation status and the LoweringPackage mapping disposition are orthogonal:

- `PROVED_KERNEL` describes formal evidence for a stated proposition. It cannot satisfy a physical obligation.
- `PROVED_BY_CHECKED_TOOL` is admissible only for the declared tool and claim scope.
- `ASSUMED` remains an assumption and must retain identity, scope and provenance; it is not proof.
- `SOURCE_REPORTED` is reported evidence, not independently verified truth.
- `MEASURED` requires qualified measurement provenance and cannot be inferred from simulation.
- `UNKNOWN` and `BLOCKED` remain unresolved and cannot satisfy a required obligation.
- `FAILED` is a known failed obligation and produces REJECT when mandatory.
  
A proof, simulation, structural check and measurement remain distinct evidence types. No cross-class substitution is permitted unless the obligation contract explicitly permits that evidence class and method.

## 5. Evidence classes, epistemic status and check outcomes

PR #148 currently has two orthogonal fields:

- `epistemic_tag`: `SOURCE_REPORTED`, `ASSUMED`, `DERIVED`, `UNKNOWN`, `MEASURED`
- `evidence_class`: `NOT_EVALUATED`, `SOURCE_RECORD`, `DERIVATION`, `SIMULATION`, `MEASUREMENT`

PR #149 adds obligation statuses and check outcomes. PR #151–#153 adds machine verdict and HOTL gate state. These vocabularies must remain separate:

| Axis | Vocabulary | Meaning |
|---|---|---|
| Obligation status | PR #149 statuses listed in §4.2 | Current epistemic/formal state of an obligation |
| Evidence class | PR #148 classes; extend only through versioned contract | Kind of evidence artifact/method |
| Epistemic status | PR #148 tags | How the claim is known or characterized |
| Check outcome | `PASS`, `FAIL`, `NOT_EVALUATED` (and `INCONCLUSIVE` only if a future check contract explicitly defines it) | Result of one verification check |
| Machine verdict | `ACCEPT`, `REJECT`, `INCONCLUSIVE` | Deterministic Conductor decision over the complete evidence snapshot |
| HOTL gate state | `BLOCKED_REJECT`, `BLOCKED_INCONCLUSIVE`, `PENDING`, `APPROVED`, `DENIED`, `EXPIRED`, `REVOKED` | Separate human-authority state |
| Workflow lifecycle | `DRAFT`, `LIFTED`, `EMBODIMENT_APPROVED`, `LOWERED`, `REFINEMENT_VERIFIED`, `ACCEPTED` | Progress label; cannot self-advance |

Rules:

1. `SIMULATION` is an evidence class, not `MEASURED`; it must never be relabeled as `MEASUREMENT`.
2. `MEASURED` requires traceable instrument, calibration, uncertainty, sample/domain and custody evidence.
3. `DERIVED` is not automatically `PROVED_KERNEL`; derivation method and evidence must be declared.
4. `SOURCE_REPORTED` does not become independently verified because a worker repeats it.
5. `NOT_EVALUATED` is not PASS and is not a failed physical design; for a required check it yields INCONCLUSIVE.
6. A check FAIL is a known contradiction and yields REJECT when the check is mandatory.
7. Unknown or missing approximation bounds remain UNKNOWN; they are never defaulted to zero.

## 6. Approximation and error accounting

For `APPROXIMATION_WITH_BOUND`, require all of:

- metric and unit;
- input/operating domain;
- explicit assumptions and dependency IDs;
- numeric or symbolic bound;
- evidence class and epistemic status;
- method/toolchain and exact source/artifact digests;
- evidence reference and verifier identity;
- composition rule and dependence assumptions when used in a system-level budget.

A missing bound, uncovered domain, unavailable required verifier or uncomposed system budget yields INCONCLUSIVE. A mathematically invalid bound, contradiction with a required limit, or known violation yields REJECT. A symbolic Lean theorem can prove a symbolic inequality under assumptions; it does not create a measured physical bound.

## 7. Quarantine reconciliation

Quarantine is orthogonal to the machine verdict. It prevents dependent artifacts from being consumed as accepted inputs while evidence is incomplete or a policy/integrity failure is unresolved.

| Trigger | Machine verdict | Quarantine effect |
|---|---|---|
| Required custody bytes unavailable, receipt missing, or input unpinned without evidence of substitution | INCONCLUSIVE | Quarantine affected outputs and all dependent descendants |
| Digest/size mismatch, conflicting identity or substituted bytes | REJECT | Quarantine affected artifacts and record integrity reason |
| Required authorization absent and action not attempted | INCONCLUSIVE | No stage advancement; quarantine any dependent output |
| Prohibited action attempted (e.g. unauthorized topology selection, paid simulation or submission) | REJECT | Quarantine affected outputs; record policy event |
| Required check NOT_EVALUATED, verifier unavailable or timeout | INCONCLUSIVE | Quarantine dependent outputs |
| Required check FAIL or known semantic mismatch | REJECT | Quarantine affected outputs |
| Required upstream obligation UNKNOWN/BLOCKED or unresolved | INCONCLUSIVE | Quarantine dependent outputs |
| Required obligation FAILED or known contradictory mapping | REJECT | Quarantine affected outputs |
| Stale/mismatched artifact or toolchain identity | REJECT when the referenced identity is demonstrably wrong; INCONCLUSIVE when the required artifact/tool is unavailable | Quarantine dependent outputs |
| Unapproved embodiment reference or incomplete embodiment identity | INCONCLUSIVE if approval/evidence is absent; REJECT if a conflicting or unauthorized embodiment was actually selected/used | Quarantine all embodiment-dependent outputs |

No quarantined artifact may satisfy a downstream required input. A machine ACCEPT is permitted only when all required dependencies are verified and no required output remains quarantined. Quarantine is never cleared by a worker status or HOTL approval alone; the underlying evidence must be re-evaluated against the exact pinned contract and artifact digests.

## 8. Deterministic reason-code precedence

### 8.1 Machine verdict rule

Collect all applicable reason codes from the immutable evidence snapshot. Do not stop at the first error and do not let iteration order determine the result.

Proposed precedence:

1. **REJECT — detected contract, binding, integrity or policy violation.** Any one conclusive violation dominates missing-evidence conditions.
2. **INCONCLUSIVE — required evidence is absent, stale-but-unverifiable, unavailable, out of scope, not evaluated or insufficient.** Applies only if no REJECT condition exists.
3. **ACCEPT — every required check and cross-package invariant passes, all identities/custody/provenance are valid, and no required dependency is quarantined.**

This preserves PR #151–#153's three-value machine verdict. There is no machine `PASS` or `PARTIAL`. A workflow stage is not the verdict.

### 8.2 Primary reason selection and stable output

- Record the complete set of reason codes and evidence references.
- Select exactly one primary reason by the precedence above, then by a frozen numeric priority within the class, then by lexicographic reason-code order as the final tie-break.
- Sort secondary reason codes and references by stable canonical identifier; never rely on JSON object insertion order, worker order or filesystem traversal.
- Record evaluator version, policy digest, contract/schema digests and evidence snapshot digest in the verdict input set.
- The same canonical inputs must produce byte-identical normalized output.

### 8.3 Proposed initial reason-code registry

| Priority | Reason code | Class / verdict | Meaning |
|---:|---|---|---|
| 10 | `CONTRACT_SCHEMA_INVALID` | ARTIFACT_FAULT / REJECT | Supplied package violates its pinned schema or strict contract shape |
| 11 | `CONTRACT_VERSION_UNSUPPORTED` | BINDING_FAULT / REJECT | Declared contract/schema version is not the pinned accepted version |
| 12 | `PACKAGE_IDENTITY_MISMATCH` | BINDING_FAULT / REJECT | Package ID/version/parent identity conflicts |
| 13 | `PACKAGE_DIGEST_MISMATCH` | INTEGRITY_FAULT / REJECT | Recomputed digest differs from declared digest |
| 14 | `ARTIFACT_SIZE_OR_HASH_MISMATCH` | INTEGRITY_FAULT / REJECT | Immutable bytes do not match expected identity |
| 15 | `DUPLICATE_OR_CONFLICTING_IDENTITY` | BINDING_FAULT / REJECT | Duplicate ID or conflicting role/digest/statement |
| 16 | `ORPHAN_OBLIGATION_REFERENCE` | BINDING_FAULT / REJECT | Downstream reference has no upstream manifest entry |
| 17 | `OBLIGATION_OMITTED` | BINDING_FAULT / REJECT | Complete downstream accounting omits required upstream obligation |
| 18 | `REQUIRED_MAPPING_UNMAPPED` | POLICY_FAULT / REJECT | Explicit UNMAPPED disposition violates required coverage |
| 19 | `ASSUMPTION_DROPPED_OR_WEAKENED` | POLICY_FAULT / REJECT | Assumption identity/scope was silently removed or weakened |
| 20 | `MAPPING_SEMANTIC_CONTRADICTION` | ARTIFACT_FAULT / REJECT | Verified mapping contradicts upstream semantics or port/type constraints |
| 21 | `APPROXIMATION_BOUND_INVALID` | ARTIFACT_FAULT / REJECT | Bound is internally invalid or demonstrably violates a mandatory limit |
| 22 | `REQUIRED_CHECK_FAILED` | ARTIFACT_FAULT / REJECT | Mandatory independently verified check failed |
| 23 | `UNAUTHORIZED_STAGE_OR_ACTION` | POLICY_FAULT / REJECT | Prohibited stage/action was attempted |
| 24 | `UNAUTHORIZED_EMBODIMENT_SELECTION` | POLICY_FAULT / REJECT | Worker selected or changed an embodiment without authority |
| 30 | `PACKAGE_EVIDENCE_MISSING` | MISSING_EVIDENCE / INCONCLUSIVE | Required package, mapping or evidence record is absent |
| 31 | `CUSTODY_UNAVAILABLE_OR_UNPINNED` | MISSING_EVIDENCE / INCONCLUSIVE | Required bytes or verified custody are unavailable |
| 32 | `EMBODIMENT_APPROVAL_MISSING` | MISSING_EVIDENCE / INCONCLUSIVE | Required approval/receipt is absent; no prohibited action established |
| 33 | `MAPPING_EVIDENCE_MISSING` | MISSING_EVIDENCE / INCONCLUSIVE | Mapping accounting is incomplete or unavailable |
| 34 | `ASSUMPTION_PROVENANCE_MISSING` | MISSING_EVIDENCE / INCONCLUSIVE | Required assumption identity/scope/provenance cannot be established |
| 35 | `APPROXIMATION_BOUND_UNKNOWN` | NOT_EVALUATED / INCONCLUSIVE | Required approximation bound is unknown or absent |
| 36 | `ERROR_COMPOSITION_UNRESOLVED` | NOT_EVALUATED / INCONCLUSIVE | Component bounds exist but required composition is not established |
| 37 | `REQUIRED_CHECK_NOT_EVALUATED` | NOT_EVALUATED / INCONCLUSIVE | Required check was not run or has no admissible result |
| 38 | `EVIDENCE_OUT_OF_SCOPE` | NOT_EVALUATED / INCONCLUSIVE | Evidence does not cover the required domain or claim |
| 39 | `TOOL_OR_VERIFIER_UNAVAILABLE` | INFRA_FAULT / INCONCLUSIVE | Required verifier/toolchain is unavailable or timed out |
| 40 | `STALE_REFERENCE_UNRESOLVED` | MISSING_EVIDENCE / INCONCLUSIVE | Freshness cannot be checked because required source/ledger state is unavailable |

This registry is a proposed starting set, not yet a frozen normative enum. Before schema work, review reason-code coverage against the complete PR #154 adversarial matrix and PR #152 regression cases. Additional codes must preserve the same category precedence and stable ordering.

### 8.4 Invalid versus unavailable distinction

- A present artifact with a wrong digest, wrong identity, invalid signature or contradictory content is REJECT.
- An artifact or verifier that is unavailable, so its digest/signature/freshness cannot be checked, is INCONCLUSIVE.
- A missing required field in a supplied package is a contract violation and REJECT.
- A required external artifact not delivered or retrievable is missing evidence and INCONCLUSIVE.
- A declared unsupported schema version is REJECT; an unavailable schema registry/reference needed to evaluate an otherwise supported version is INCONCLUSIVE.

## 9. Relationship to PRs #151–#154

- **PR #151:** governs trust flow, verifier-generated evidence, canonicalization, nonce/revocation ordering, failure taxonomy, simulation classes and separate HOTL state. No worker claims may enter verdict computation as truth.
- **PR #152:** its synthetic evaluator is a separate trust-boundary prototype. Its synthetic ACCEPT cannot be treated as handoff acceptance. The handoff evaluator may reuse test design ideas but must not import caller-controlled expected bindings or synthetic check claims as trusted state.
- **PR #153:** MachineVerdictRecord is the authoritative verdict envelope. It is generated from Conductor-controlled ledger/evidence snapshot, not copied from PR #148 `result.status` or worker output.
- **PR #154:** adversarial cases should be cross-referenced to the reason-code registry before executable tests. Precedence and expected outcomes must be frozen before implementing those tests.

HOTL remains separate and authenticated in production. Synthetic tests may validate declared shape/binding logic only; they cannot authenticate a real human or authorize physical work.

## 10. Synthetic evaluator input boundary

Only after this reconciliation is accepted should Issue #159 define schemas for synthetic fixtures. The evaluator's inputs should be:

- four package-shaped synthetic records with stable IDs, versions and content digests;
- a pinned evaluator contract and policy fixture;
- a synthetic evidence snapshot containing explicit verifier/check records;
- an expected result oracle used only by tests, never accepted as evaluator input;
- explicit synthetic trust-adapter labels so fixtures cannot be confused with production custody, signatures, ledger or kernel evidence.

The evaluator must derive the result from the records and pinned policy. It must not accept caller-supplied `expected_bindings`, `trusted=true`, `verdict`, `quarantined=false`, or HOTL approval as authoritative facts. Synthetic ACCEPT means fixture conformance only.

## 11. Open decisions before schema freeze

1. Whether PR #148 v0.2.0 remains a legacy KKA lowering adapter or receives a versioned extension for typed embodiment and mapping references.
2. Canonical ID/digest representation and multiplicity rules for obligations, assumptions, mappings, constraints and evidence.
3. Exact relationship between G1–G4 and L0–R0 prerequisites; no implicit redefinition.
4. Whether check outcomes remain exactly PASS/FAIL/NOT_EVALUATED, with infrastructure and scope reasons carried separately, or add an explicit UNAVAILABLE outcome in a new version.
5. Exact reason-code registry and numeric priorities after crosswalk to PR #154.
6. Which fields are mandatory at architecture-neutral stages where no embodiment exists.
7. Canonical serialization profile and schema pinning, aligned with PR #151 RFC 8785 requirements.

No schema or evaluator code should be started until these decisions are reviewed and the reconciliation vocabulary is accepted.

## 12. Acceptance checklist for this reconciliation

- [ ] Four-object field mapping reviewed, including every declared gap.
- [ ] Stage relation accepted without conflating stage and authorization.
- [ ] Obligation dispositions and status axes accepted.
- [ ] Evidence class / epistemic tag / check outcome / machine verdict / HOTL state separation accepted.
- [ ] Quarantine rules and REJECT-versus-INCONCLUSIVE cases accepted.
- [ ] Reason-code registry and deterministic precedence accepted.
- [ ] PR #154 adversarial matrix crosswalk complete.
- [ ] Human owner approves the reconciled contract before schemas or implementation.

**Current disposition:** REVIEW DRAFT / NOT ACCEPTED. This artifact is a contract reconciliation proposal only.
