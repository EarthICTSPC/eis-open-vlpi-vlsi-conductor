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


---

# Addendum A — Reusable theory, many lowerings, gate crosswalk and adversarial reason-code reconciliation

**Status:** Review amendment to v0.1.0; not accepted or frozen  
**Date:** 2026-12-22

## A1. EIS operating model: one reusable theory foundation, many independent engineering realizations

EIS's intended architecture is explicitly **one-to-many**, not a repeated full lift for every embodiment:

`Reusable physics/formal foundation → many application and embodiment-specific lowering efforts`

The PhysLib / PhysTian foundation is a reusable, versioned body of mathematical definitions and kernel-checked theorems. The intention is to establish the applicable physics once, preserve its exact proof and assumption identity, and reuse that evidence by immutable reference across many subsequent engineering efforts.

Each lowering effort may be different in topology, PDK, foundry, process, component catalog, packaging, constraints, commercial scope and confidentiality. Some efforts are open research artifacts in the GitHub EIS digital-twin knowledge base; other efforts are closed/proprietary and must remain in access-controlled repositories, artifact stores and tenant scopes.

This is a deliberate separation:

- **Theory once:** reusable PhysLib / PhysTian definitions, assumptions, theorem statements, proof artifacts, dependency/toolchain identity, axiom inventory and independent verifier reports.
- **Engineering many times:** independent application bindings, approved embodiment contracts, mapping manifests, generated artifacts, physical checks, simulation or measurement evidence, and refinement closeout for each effort.
- **Open learning:** public/open lowering work may contribute appropriately licensed and non-confidential reusable methods, generic defect patterns, test fixtures, component knowledge and lessons to the GitHub digital twin.
- **Closed execution:** proprietary topology choices, customer/foundry inputs, designs, layouts, schedules, process windows, performance results, measurement data and trade secrets remain private unless an explicit rights and disclosure decision permits publication.

A single reusable proof does **not** prove every later embodiment. It proves only its pinned proposition under its pinned assumptions and formal environment. A lowering effort must show that its own obligations instantiate or depend on those exact theorem statements, and must separately establish realization validity and refinement correspondence. New assumptions, changed theorem statements, changed dependencies or changed formal semantics require a new version and re-verification of the affected proof package. A new PDK or physical implementation does not automatically invalidate a pure mathematical theorem, but it does create new mapping and physical-evidence obligations.

### A1.1 Reuse and invalidation rules

1. A reusable `PhysicsFoundationPackage` (name provisional) is content-addressed and immutable: PhysLib/PhysTian commit, Lean/Lake/Mathlib/dependency pins, theorem-signature manifest, assumptions, axiom inventory, build artifacts and trusted verifier report are all bound.
2. A LiftPackage may reference one or more accepted foundation package digests. It must identify exactly which theorem IDs/statements it consumes; a package-level reference without obligation-level linkage is insufficient.
3. LoweringPackage instances reference the LiftPackage and foundation digests but do not copy or rewrite their proofs. Each instance creates its own mapping and realization obligations.
4. The same physics theorem may support many lowerings if the theorem statement, assumptions and applicability conditions are unchanged. No re-proof is required merely because the downstream design, customer, foundry or PDK differs.
5. Any theorem/assumption/dependency change creates a new foundation version. Conductor computes the affected dependent packages and marks their formal reuse status as requiring compatibility review or re-verification; it must not silently rewrite prior evidence.
6. A physical-model or measured result is never promoted into the reusable physics proof package merely because it was observed in one lowering.
7. A lowering-specific empirical finding may become a reusable open engineering rule only after rights review, scope/generalizability review, provenance preservation and explicit publication approval.

### A1.2 Open and closed lowering trust/data boundary

The Conductor must distinguish **knowledge reuse** from **artifact disclosure**.

| Data class | Open GitHub digital twin | Closed lowering tenant |
|---|---|---|
| EIS-authored abstract contracts and reusable physics theorem references | Publishable when approved | May be referenced by digest |
| Generic schemas, validators, synthetic fixtures, reason-code definitions | Open by default when cleared | Same pinned versions may be consumed |
| Generic methods and non-confidential lessons | Publish after review | May contribute only after sanitization and approval |
| Customer/foundry identity, NDA materials, PDK access credentials | Never publish by default | Restricted to authorized tenant and purpose |
| Proprietary mapping, topology, netlist, layout, schedule, parameters | Never publish by default | Tenant-private |
| Raw simulation, measurement, process and yield data | Never publish by default | Tenant-private; share only with explicit rights |
| Derived aggregate claims | Publish only with disclosure, provenance and claim-scope approval | Retain private until approved |

Cross-tenant access is deny-by-default. Content hashes may themselves reveal correlation or possession and are not automatically public metadata. A closed tenant may consume an open package by immutable digest without uploading its proprietary descendants to the public repository. Public CI must not receive private inputs, secrets, protected artifacts or logs. Open and closed workers require separate credentials, storage namespaces, retention policy and audit trails.

The open repository is EIS's learning/digital-twin knowledge base, not a mirror of every closed design. Conductor's contract and verification semantics can be common while artifact visibility and authorization remain tenant-scoped.

### A1.3 Proposed reusable package boundary

The four handoff objects remain valid, with one additional reusable upstream package concept:

- `PhysicsFoundationPackage`: PhysLib/PhysTian mathematical foundation and reusable proof evidence.
- `LiftPackage`: application-specific semantics, assumptions and obligations; references applicable PhysicsFoundationPackage theorem IDs.
- `EmbodimentContract`: one separately approved target technology/process/component contract, possibly absent during architecture-neutral exploration.
- `LoweringPackage`: one realization attempt against one exact LiftPackage + EmbodimentContract.
- `RefinementEvidencePackage`: independently verified evidence for that particular lowering instance.

The `PhysicsFoundationPackage` is not a fifth stage in every design pipeline. It is a reusable dependency that may be developed and qualified once, then referenced by many LiftPackages. This avoids repeating fundamental physics proofs while preserving application-specific formal obligations.

## A2. Exact G1–G4 relationship: two different gate families must not be conflated

The repository has two different uses of gate labels:

1. PR #146 defines **application/KKA evidence gates G1–G4**.
2. PR #148 defines **lowering authorization predicates** in `authorization_gates`: `g1_execution_approved`, `embodiment_binding_approved`, `paid_sim_approved`, `fab_release_approved`.

They are not the same gate system. PR #148 does not define G2, G3 or G4 authorization booleans. Therefore no mapping may rename the PR #148 booleans as G1–G4.

### A2.1 PR #146 evidence gates to PR #149 lifecycle

| PR #146 evidence gate | Exact purpose in PR #146 | PR #149 lifecycle relation | What it establishes / does not establish |
|---|---|---|---|
| G1 Workload identity | Rights-cleared immutable data/model/config/evaluation identity | L0 Application Contract input | Establishes the identity and rights boundary of the problem; not algorithm correctness |
| G2 Algorithm characterization | Independent operation graph, operand schedule, memory/data movement and reference baseline | L0 completion plus L2 Architecture Abstraction | Establishes characterized workload/algorithm semantics and resource/dataflow description; not candidate optical implementation |
| G3 Candidate operator | Exact function, interface, error budget, update cadence and hybrid fallback | L2 Architecture Abstraction and D0 inputs | Establishes a candidate operator contract and its bounds/fallback; not embodiment approval or physical realization |
| G4 Formal contract | Lean specification of selected abstract semantics and properties; assumptions explicit | L1 Formal Lift (with L2 candidate semantics as input) | Establishes kernel-checked properties of the stated abstract contract under declared assumptions; not physical correctness |

PR #146 gate outcomes are `PASS`, `FAIL`, `INCONCLUSIVE` or `NOT_APPLICABLE`. These are gate outcomes, not the MachineVerdict vocabulary. PR #151–#153 MachineVerdict remains `ACCEPT`, `REJECT`, `INCONCLUSIVE`. A PR #146 `PASS` cannot by itself create a MachineVerdict ACCEPT; Conductor must evaluate the pinned evidence snapshot and all required obligations.

### A2.2 PR #148 authorization predicates to PR #149 lifecycle

| PR #148 field | Scope | Lifecycle relation | Normative interpretation |
|---|---|---|---|
| `g1_execution_approved` | Execution authorization for the requested lowering task | Task-level authorization prerequisite; not PR #146 G1 | Must be a Conductor/HOTL-backed authorization record, not worker boolean. |
| `embodiment_binding_approved` | Permission to bind/use an already approved embodiment | E0 Embodiment Authorization | Does not select an embodiment and does not prove it works. Must bind exact immutable EmbodimentContract ID/version/digest and scope. |
| `paid_sim_approved` | Paid simulation authorization | P0-related separate authorization | PR #148 v0.2.0 schema fixes this to `false`; no paid simulation is authorized by this reconciliation. |
| `fab_release_approved` | Permission to prepare the specifically scoped fab package | Late lowering/package preparation, after applicable D0/D1/P0 evidence | Not submission, tapeout, fabrication or release authorization. A separate explicit HOTL authorization is required for any such action. |

PR #148 requested lowering stages map to PR #149 lifecycle as already proposed in §3, but the relationship is a prerequisite relation, not a renaming. PR #146 G1–G4 are upstream evidence gates; PR #148 booleans are task authorization predicates; PR #149 L0–R0 are engineering lifecycle gates; PR #151–#153 verdicts are machine decisions. Four distinct axes.

## A3. PR #154 30-case adversarial matrix crosswalk

The following crosswalk preserves the exact PR #154 reason-code spellings. The initial reason-code registry in §8.3 of v0.1.0 is therefore **not frozen** and must be extended/reconciled before schema work.

| PR #154 case | Required canonical reason code | Outcome | Proposed precedence class |
|---|---|---|---|
| MV-001 worker supplies verdict | `WORKER_VERDICT_FIELD_FORBIDDEN` | REJECT | Authority/schema violation |
| MV-002 invalid verdict signature | `VERDICT_SIGNATURE_INVALID` | REJECT | Integrity |
| MV-003 signing key absent from authenticated registry | `SIGNING_KEY_NOT_TRUSTED` | REJECT | Trust/policy |
| MV-004 trust registry unavailable | `TRUST_REGISTRY_UNAVAILABLE` | INCONCLUSIVE | Infrastructure/evidence unavailable |
| MV-005 fake/mismatched import-cone digest | `IMPORT_CONE_DIGEST_MISMATCH` or `IMPORT_CONE_EVIDENCE_UNAVAILABLE` | REJECT if recomputation contradicts; otherwise INCONCLUSIVE when source/provenance unavailable | Integrity dominates; else missing evidence |
| MV-006 `sorryAx` in trusted inventory | `FORBIDDEN_SORRY_AX` | REJECT | Formal policy |
| MV-007 worker omits `sorryAx` claim | `WORKER_AXIOM_CLAIM_IGNORED` | Audit metadata only; verdict from trusted inventory | No verdict by itself |
| MV-008 non-allowlisted axiom | `AXIOM_POLICY_VIOLATION` | REJECT | Formal policy |
| MV-009 kernel replay/axiom tool unavailable | `KERNEL_REPLAY_UNAVAILABLE` | INCONCLUSIVE | Infrastructure |
| MV-010 nonce/report replay | `NONCE_REPLAY` | REJECT | Ledger/authority |
| MV-011 nonce claimed by conflicting report | `NONCE_REPORT_CONFLICT` | REJECT | Ledger/binding |
| MV-012 nonce state unavailable | `NONCE_STATE_UNAVAILABLE` | INCONCLUSIVE | Infrastructure |
| MV-013 input omission/extra/role/digest/size mismatch | `INPUT_MULTIPLICITY_OR_BINDING_MISMATCH` | REJECT | Binding/integrity |
| MV-014 duplicate UNIQUE input | `UNIQUE_INPUT_DUPLICATED` | REJECT | Binding |
| MV-015 multiset multiplicity drift | `INPUT_MULTISET_DRIFT` | REJECT | Binding |
| MV-016 input bytes/custody unavailable | `INPUT_CUSTODY_UNAVAILABLE` | INCONCLUSIVE | Missing evidence |
| MV-017 revocation head ahead of applied state | `REVOCATION_STATE_NOT_CAUGHT_UP` | INCONCLUSIVE | Trust-state unavailable |
| MV-018 key/artifact confirmed revoked | `SIGNING_KEY_REVOKED` or `ARTIFACT_REVOKED` | REJECT | Trust/policy |
| MV-019 revocation evidence unavailable | `REVOCATION_EVIDENCE_UNAVAILABLE` | INCONCLUSIVE | Infrastructure |
| MV-020 checkpoint stale/rollback or freshness unknown | `STALE_CHECKPOINT` or `CHECKPOINT_FRESHNESS_UNKNOWN` | REJECT if rollback proven; otherwise INCONCLUSIVE | Integrity dominates; else missing evidence |
| MV-021 checkpoint digest mismatch | `CHECKPOINT_DIGEST_MISMATCH` | REJECT | Integrity |
| MV-022 external anchor unavailable | `EXTERNAL_ANCHOR_UNAVAILABLE` | INCONCLUSIVE | Missing evidence |
| MV-023 schema validator unavailable | `SCHEMA_VALIDATOR_UNAVAILABLE` | INCONCLUSIVE | Infrastructure |
| MV-024 schema violation | `SCHEMA_VIOLATION` | REJECT | Contract/schema |
| MV-025 toolchain mismatch / attestation unavailable | `TOOLCHAIN_BINDING_MISMATCH` or `TOOLCHAIN_ATTESTATION_UNAVAILABLE` | REJECT if mismatch proven; otherwise INCONCLUSIVE | Binding dominates; else missing evidence |
| MV-026 duplicate keys/ambiguous canonical payload | `NON_CANONICAL_OR_AMBIGUOUS_PAYLOAD` | REJECT | Integrity/canonicalization |
| MV-027 signature omits required fields | `VERDICT_SIGNATURE_SCOPE_INCOMPLETE` | REJECT | Integrity/authority |
| MV-028 invalid HOTL receipt | `HOTL_AUTHORIZATION_INVALID` | REJECT promotion; machine verdict unchanged | Human authorization |
| MV-029 HOTL identity service unavailable | `HOTL_AUTHORIZATION_UNAVAILABLE` | INCONCLUSIVE promotion state / PENDING | Infrastructure; no progression |
| MV-030 synthetic fixture escalates to production trust | `SYNTHETIC_SCOPE_ESCALATION` | REJECT | Scope/policy |

Additional reason codes required by the four-object handoff contract (e.g. `OBLIGATION_OMITTED`, `ASSUMPTION_DROPPED_OR_WEAKENED`, `REQUIRED_MAPPING_UNMAPPED`, `APPROXIMATION_BOUND_UNKNOWN`) remain valid handoff-domain codes. The complete registry is the union of the MachineVerdict trust-boundary codes and the handoff-semantic codes, with explicit domain namespaces or collision-free canonical names.

## A4. Frozen decision precedence proposal

Reason-code priority is evaluated over the complete evidence snapshot; the evaluator must collect all findings before choosing a primary reason. The deterministic precedence is:

1. **REJECT / affirmative violation:** proven schema/contract violation, digest/signature/canonicalization mismatch, identity or multiset mismatch, replay/conflict, confirmed revocation, forbidden axiom, failed required check, semantic contradiction, unauthorized action, invalid HOTL receipt when promotion is attempted, or synthetic-to-production scope escalation.
2. **INCONCLUSIVE / inability to establish:** unavailable bytes, verifier, registry, nonce/revocation/checkpoint/anchor service, missing approval not acted upon, unperformed required check, unresolved assumption, stale freshness that cannot be established, or incomplete evidence.
3. **ACCEPT:** all required authenticated checks pass over the same immutable snapshot; no unresolved required obligation; all identities, custody, provenance and policy constraints pass; no dependency is quarantined.
4. **HOTL promotion remains a separate decision:** even MachineVerdict ACCEPT does not promote a consequential state without a valid scoped, unexpired, ledger-authenticated approval. Invalid attempted approval is rejected; absent approval simply blocks progression.

Within each verdict class, sort reason codes by a frozen numeric priority and then lexicographically. Preserve every reason code in the record; exactly one is primary. The primary reason must not suppress secondary integrity/policy findings. Worker-supplied order is ignored.

**Proposed freeze condition:** do not freeze the registry until (i) every PR #154 case has exactly one canonical code or explicitly documented two-branch code, (ii) all handoff semantic codes are collision-free, (iii) each code has class, severity, evidence requirement and expected disposition, and (iv) mixed-fault tests demonstrate REJECT dominates INCONCLUSIVE regardless of input order.

## A5. Consequences for Issue #159 and the synthetic evaluator

The synthetic evaluator must model one reusable upstream physics foundation and multiple independent lowering instances. It must not assume a single embodiment or one linear global project state.

Minimum synthetic model should include:
- one synthetic immutable PhysicsFoundationPackage with at least two theorem/obligation references;
- one LiftPackage referencing the foundation by digest;
- two distinct EmbodimentContracts with deliberately different identities/domains;
- two LoweringPackages, each bound to the same LiftPackage but a different EmbodimentContract;
- separate RefinementEvidencePackages and MachineVerdict inputs for each lowering;
- one open/public example branch and one closed/private metadata-only example, with no confidential artifact bytes in public fixtures;
- negative fixtures for theorem/assumption drift, accidental cross-tenant artifact reference, wrong embodiment binding, and attempted publication of a private artifact.

A synthetic ACCEPT on lowering A must not accept lowering B, and a failed or quarantined lowering B must not invalidate the reusable physics theorem package unless the failure reveals a defect in the theorem, assumptions or shared foundation dependency. If the foundation is revised or revoked, all dependent lowerings must be identified by digest and re-evaluated according to the change's impact.

This is still a test model proposal. It does not authorize a real closed design, private customer data, PDK execution, physical work, paid compute or production evaluator integration.

## A6. Revised gate status

| Review item | Current result |
|---|---|
| Four-object field mapping | Draft complete; schema extension gaps identified |
| G1–G4 relation | Clarified: PR #146 evidence gates, not PR #148 authorization booleans |
| PR #154 adversarial crosswalk | All 30 cases mapped above; exact codes preserved |
| Reason-code precedence | Deterministic proposal complete; registry still needs canonical domain merge and mixed-fault tests before freeze |
| Reusable physics / many lowerings | Added as first-class one-to-many architecture and open/closed knowledge boundary |
| Synthetic evaluator schema/fixtures | Not started; remains blocked pending human review and contract acceptance |

**Disposition:** REVIEW AMENDMENT / NOT ACCEPTED. No schema or evaluator implementation is authorized by this addendum.


## A7. Open Conductor alpha boundary and reusable-foundation contract review

**Open alpha scope: PUBLIC_ONLY.** The open alpha accepts only public, rights-cleared, non-confidential inputs and artifacts. A non-public classification is rejected before worker dispatch and before any input value, identifier, digest, filename or metadata is written to public logs. The alpha does not accept private references or proprietary descendants. Closed tenancy, private workers/stores, cross-tenant authorization, geopolitical controls and closed audit/retention requirements are explicitly deferred; this open implementation makes no claim to provide them.

The public-only rule applies to every input and artifact reference in a task graph, not merely the root task. Classification is inherited conservatively: any non-public or unknown classification makes the complete task graph ineligible for public dispatch. Public hashes and metadata are not automatically safe to disclose. Public synthetic fixtures use fabricated identifiers and contain no real private metadata.

The following reusable-foundation rules are normative for future schema/evaluator versions:

1. **Foundation state:** distinguish CANDIDATE, ACCEPTED, SUPERSEDED and REVOKED. Digest identity does not imply acceptance. Only ACCEPTED foundations may satisfy required theorem dependencies.
2. **Theorem applicability record:** each theorem record binds stable theorem ID, exact statement digest, assumption-set digest, dependency-closure digest, formal-environment digest, axiom-policy identity, and explicit applicability conditions.
3. **Lift obligation linkage:** each LiftPackage obligation declares DISCHARGED_BY_THEOREM, DEPENDS_ON_THEOREM, or OUTSIDE_FOUNDATION, with exact theorem reference and proposition/instantiation digest where applicable. A package-level reference alone is insufficient.
4. **Compatibility evaluation:** Conductor evaluates the declared application domain and assumptions against theorem applicability conditions. A mismatch is REJECT; missing/unknown compatibility evidence is INCONCLUSIVE. Matching hashes alone do not establish applicability.
5. **Impact and revocation:** foundation dependency edges are immutable and queryable. Supersession/revocation blocks new use according to policy and triggers descendant impact review. Historical verdicts remain immutable and are never silently rewritten.
6. **Reproducibility:** bind Lean, Lake, Mathlib, imported source closure, build configuration, axiom policy and trusted verifier identity. A cached build result is not proof replay; replay evidence must identify the actual verification operation and result.

These rules preserve one accepted reusable foundation supporting many independently evaluated application and embodiment lowerings. They do not require re-proving an unchanged theorem solely because a downstream embodiment changes.

## A8. Open alpha release ladder

The labels are maturity gates, not separate product tracks:

| Milestone | Meaning | Minimum exit evidence |
|---|---|---|
| Straw | Public contract and CLI/API shape | Versioned public schema, invariants, runnable synthetic walkthrough |
| Wood | Minimal local executable Conductor | Public-only intake, immutable package references, worker/result separation, append-only evidence ledger, deterministic three-valued verdict, positive and adversarial tests |
| Iron | Hardened open single-operator implementation | Canonicalization, digest/custody checks, replay controls appropriate to public-only scope, mixed-fault precedence tests, reproducible CI |
| Alpha | First usable open release | End-to-end public workflow, documented limitations, no closed-tenant security claim |
| Beta | Broader open pilot | Independent reproducibility, stable regression and compatibility policy, operational issue triage |

The first Wood implementation is deliberately local and single-operator. It is not a distributed or multi-tenant security boundary. Closed security work is outside the open-alpha critical path.

## A9. Synthetic fixture implementation acceptance

The first executable fixture contains one accepted synthetic foundation with two theorem records, one LiftPackage referencing both, two public EmbodimentContracts, and two independent LoweringPackages. Each lowering has its own evidence and verdict. The fixture must prove that an ACCEPT for lowering A does not accept lowering B.

Adversarial cases include theorem statement/assumption drift, missing applicability evidence, wrong embodiment binding, omitted obligation mapping, non-public input rejection before dispatch, foundation revocation/supersession, and mixed-fault order independence. All identifiers and digests are fabricated synthetic values.

**Scope:** public synthetic tests only. No closed tenant is simulated; no PDK, simulation, paid compute, physical, foundry, measurement, production or release action is authorized.


## A10. Implementation status update — public Wood vertical slice

This section supersedes the earlier A6 statement that synthetic evaluator schemas and fixtures had not started.

**Added on the PR #160 branch:**
- conductor_wood/schema/multi-lowering.schema.json: public synthetic multi-lowering JSON Schema.
- conductor_wood/fixtures/shared-foundation-two-lowerings.json: one accepted synthetic foundation, two theorem records, one LiftPackage, two public embodiments and two independent lowerings.
- conductor_wood/runtime.py: local evaluator with independent three-valued verdicts and PUBLIC_ONLY dispatch guard.
- conductor_wood/ledger.py: local SQLite append-only event ledger separating untrusted worker results from Conductor machine verdicts.
- conductor_wood/test_runtime.py and .github/workflows/eis-conductor-wood-acceptance-001.yml: positive/adversarial tests and CI workflow.

The CI run on the corrected test commit must pass both schema/fixture validation and the test suite before the Wood slice is considered technically green. An earlier run failed because the test file contained literal escaped newline characters; that defect was corrected and the rerun is the authoritative check. A passing synthetic workflow is not production acceptance and does not freeze the full reason-code registry, implement cryptographic custody, prove theorem applicability beyond the synthetic checks, or provide closed-tenant isolation.

| Gate | Status |
|---|---|
| Contract A7–A9 | Added to review draft; not human-accepted/frozen |
| Public fixture JSON parse | PASS |
| Schema/fixture CI | PASS — GitHub Actions run #20 |
| Wood unit/adversarial CI | PASS — 14 tests, run #20 |
| Local durable ledger | Implemented as local SQLite prototype; not multi-host |
| Open alpha | NOT RELEASED |
| Closed security | DEFERRED |

No merge, deployment, production integration, paid compute, PDK execution, simulation, foundry, physical, measurement or release is authorized.


**CI evidence:** GitHub Actions run [#20](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51122082283) completed successfully on test commit bb0afee7883f30c5087fe768f3a0260d30d1efbb. Schema validation passed and all 14 unit/adversarial tests passed. A subsequent README-only documentation commit does not alter the tested Python/schema/fixture paths. This is a synthetic Wood vertical-slice pass, not production acceptance or full contract freeze.
