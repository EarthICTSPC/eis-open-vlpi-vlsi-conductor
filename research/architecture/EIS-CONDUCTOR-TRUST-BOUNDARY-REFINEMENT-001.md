# EIS-CONDUCTOR-TRUST-BOUNDARY-REFINEMENT-001

**Status:** Proposed specification refinement; draft review artifact  
**Version:** 0.1.0  
**Date:** 2026-12-19  
**Parent specification:** EIS-CONDUCTOR-INTERNAL-ARCHITECTURE-001 v0.1.0  
**Review inputs:** Independent Claude review of §7; DeepSeek assessment and extensions  
**Implementation status:** Not implemented, tested, or CI-qualified by this document  
**Authority:** Earth ICT, SPC human owner retains policy, approval, and merge authority

## 1. Purpose and disposition

This document refines the trust-boundary, verifier-report, verdict, ledger, and HOTL portions of the parent Conductor architecture specification. It records the combined review findings, adopts or qualifies proposed resolutions, and defines testable requirements for a later implementation.

The reviews are design inputs, not independent security audits, formal proofs, CI results, or acceptance-gate decisions. Agreement among language models is not verification evidence.

### 1.1 Disposition summary

| Finding area | Disposition | Required change |
|---|---|---|
| Meta-level `isDefEq` as statement-match boundary | ADOPT | Kernel-checked wrapper declaration plus controlled replay |
| Raw worker claims routed to verdict engine | ADOPT | Route claims only to evidence intake/verifiers; verdict consumes verified records |
| Key retirement based on signer `issued_at` | ADOPT | Use ledger receipt ordering and revocation sequence |
| PARTIAL verdict and HOTL circularity | ADOPT | Three machine verdicts; separate gate/authority state |
| Ambiguous failure classification | ADOPT | Versioned failure taxonomy and recorded reason class |
| Unanchored hash chain | ADOPT | Signed checkpoints and independently retained external anchors |
| Missing versus unlisted/duplicate inputs | ADOPT | Distinguish missing evidence from binding/integrity violations |
| Canonical report bytes and incomplete toolchain pin | ADOPT | JCS profile, explicit digest/signature coverage, complete pin set |
| Mode A/Mode B policy | ADOPT WITH REFINEMENT | Contract-declared mode; independent hosts use same pinned toolchain by default |
| Text scans as security controls | ADOPT | Retain scans as lint only; use structural proof/artifact checks |
| Design/operational policies inferred from source scans | ADOPT | Evidence class, verification method, and decision effect per policy |
| Simulation evidence ambiguity | ADOPT | Informational versus verdict-supporting simulation evidence |
| Nonce lifecycle | REFINE | Separate issue, claim, acceptance, rejection, expiry states |
| Axiom output normalization | ADOPT | Set semantics with deterministic canonical representation |
| Semantic adequacy of pinned signatures | RESIDUAL RISK | Two-person human review, witnesses, mutation tests; no claim of complete automation |

## 2. Trust boundary and evidence routing

### 2.1 Normative routing

Worker Result envelopes and worker claims are untrusted submissions. They may identify candidate artifacts and report what the worker believes it completed. They are not admissible as authoritative evidence for a verdict.

Required logical flow:

1. Worker submits Result envelope and candidate artifact references.
2. Ingress validates envelope structure and attempt binding.
3. Artifact custody service retrieves bytes by content identity and independently verifies digest and size.
4. The relevant verifier evaluates the candidate artifact against pinned contract, policy, and inputs.
5. The verifier emits a signed report with exact bindings and verification outcomes.
6. Evidence ledger records the report, custody receipts, and provenance.
7. Verdict engine evaluates the immutable evidence snapshot and pinned contract/policy.
8. HOTL gate separately evaluates any required human authorization.
9. Orchestrator advances only when both technical verdict and authority conditions permit it.

The verdict engine MUST NOT read raw worker claims, worker-supplied booleans, or worker-supplied exit codes as authoritative evidence. Raw claims may be retained for diagnostics and comparison, with provenance marked untrusted.

### 2.2 Corrected logical diagram

```mermaid
flowchart TB
  W[Untrusted worker] --> R[Result ingress]
  R --> A[Artifact custody and content verification]
  R --> C[Untrusted claim archive]
  A --> V[Independent verifiers]
  V --> SR[Signed verification reports]
  A --> L[Evidence ledger]
  SR --> L
  L --> E[Immutable evidence snapshot]
  E --> D[Deterministic verdict engine]
  D --> VR[Machine verdict record]
  VR --> H[HOTL authority gate]
  H --> HR[Scoped human decision record]
  VR --> O[Orchestrator]
  HR --> O
  O --> N[Authorized next stage]
```

This is a logical trust-flow diagram, not a deployment topology. Implementations MUST preserve the data and authority boundaries even if services initially run in one CI environment.

### 2.3 Trust separation

At minimum, separate credentials and capabilities are required for:
- Lean verifier report signing;
- verdict record signing;
- ledger checkpoint signing;
- human HOTL approval;
- artifact-store integrity and access control.

The HOTL approval key MUST remain under human-controlled custody, not be made available to the Conductor worker or orchestration process. Artifact bytes MUST be content-addressed and independently re-hashed on read. A content ID is not proof that the bytes retrieved later still match.

Conductor compromise remains a residual systemic risk. Key separation, least privilege, independent checkpoints, and external anchoring reduce blast radius but do not make a compromised control plane trustworthy.

## 3. Kernel-checked obligation matching

### 3.1 Defect and replacement

A meta-level `isDefEq` comparison is not the acceptance boundary. Reducibility settings, environment extensions, unification hints, transparency modes, or other elaboration context may influence a MetaM comparison. The specification MUST NOT claim that a successful MetaM `isDefEq` result alone establishes kernel acceptance of a submitted proof for a pinned proposition.

For each required obligation, the verifier generates a wrapper declaration whose expected type is taken from the pinned signature module and whose value is the submitted theorem:

```lean
import PinnedSignatures
import AgentModule

theorem verifier_obligation_i : PinnedSignatures.obligation_i :=
  @AgentModule.submitted_theorem_i
```

The actual generated names and declarations are contract-defined. The wrapper source MUST be generated by the verifier, not supplied or modified by the worker. The Lean kernel must accept the wrapper declaration in the controlled environment. Missing declarations, type mismatch, or kernel rejection are failures for that attempt.

### 3.2 Controlled environment

The wrapper check MUST execute in a fresh, isolated Lean process with:
- the pinned Lean/toolchain identity;
- the pinned signature module and its complete transitive import closure;
- the content-addressed agent module and its complete transitive import closure;
- verifier-generated wrapper source;
- no agent-controlled imports, options, environment extensions, macros, or build scripts beyond the pinned module artifacts admitted by the contract.

The signature module MUST be type-checked in isolation before wrapper elaboration. Its transitive import cone, toolchain, package manifest, and all dependency digests MUST be pinned. A changed transitive dependency changes the trust-root identity and requires a new signature-module digest and approval.

The agent module must be elaborated in an environment containing the exact pinned signature module. If it imports an incompatible or different signature-module version, wrapper construction must fail rather than silently resolve a substitute.

### 3.3 Replay and axiom audit

The acceptance evidence comprises jointly required checks:
1. Isolated signature-module validation.
2. Kernel-accepted verifier-generated wrapper declarations.
3. Axiom dependency audit under the pinned policy.
4. Independent replay of the proof-bearing artifact in a controlled environment.

No one check is sufficient in isolation. In particular, `#print axioms` is a MetaM-level reporting command, not itself a kernel judgment. Its output is useful only when interpreted in the sound, pinned environment established by the other checks.

The replay tool, version, binary/image digest, invocation profile, and output digest MUST be recorded. The chosen replay implementation (including any lean4checker-style checker) MUST be validated against the exact Lean version and artifact format before being relied upon. The spec MUST state precisely what replay rechecks and what it does not recheck; tool naming alone is not a security argument.

Wrapper elaboration timeout, replay timeout, unavailable checker, or incomplete audit yields INCONCLUSIVE, never ACCEPT. The report records which phase timed out, elapsed time, configured heartbeat/wall-clock budget, and resource-limit profile.

Text scans for `set_option`, `unsafe`, macros, opaque declarations, or native evaluation MAY be retained as lint and anomaly detection. They MUST NOT be represented as the security boundary or as a substitute for kernel/replay evidence.

### 3.4 Axiom inventory semantics

Axiom dependencies are treated as a mathematical set, not an ordered list. The report representation MUST:
- deduplicate entries;
- sort identifiers deterministically;
- preserve exact fully qualified names;
- distinguish an empty set from a missing/unavailable audit;
- apply a pinned allowlist policy;
- reject `sorryAx` and all explicitly forbidden dependencies.

An axiom list supplied by the worker is not admissible. The trusted verifier generates the inventory from the validated proof environment. Any allowlist (for example, classical or quotient-related axioms) requires an explicit policy decision; this document does not declare a universal allowlist.

### 3.5 Signature-module semantic trust root

The pinned signature module is a semantic trust root. Kernel acceptance proves conformance to the declared proposition, not that the proposition adequately captures the intended engineering requirement.

Required safeguards:
- closed, digest-pinned transitive import cone;
- isolated type-check result and digest;
- non-vacuity witnesses for each obligation family;
- mutation tests that weaken, falsify, or omit selected hypotheses and demonstrate expected rejection;
- two-person approval of signature-module changes;
- separation between author and approver;
- explicit human review of correspondence between informal requirement and formal proposition.

These controls reduce risk; they do not prove semantic adequacy. That residual risk MUST remain visible in the contract and approval record.

## 4. Verifier report integrity and lifecycle

### 4.1 Canonical bytes and digest/signature coverage

The report contract MUST pin a canonicalization profile. The proposed default is JSON Canonicalization Scheme (JCS), RFC 8785, subject to implementation and interoperability tests.

The signed payload is the JCS serialization of the report with `report_digest` and `signature` fields omitted. The report digest is SHA-256 over exactly those canonical bytes. The signature is computed over the same canonical bytes using the one algorithm pinned by the applicable contract/policy. The report MUST carry the resulting digest and signature as separate fields.

The verifier MUST reject:
- unknown or unpinned canonicalization profiles;
- algorithm downgrade or unapproved signature algorithms;
- ambiguous duplicate JSON keys;
- invalid UTF-8 or non-conforming canonicalization inputs;
- mismatched recomputed digest;
- mismatched signature;
- unknown or revoked signer identity.

The implementation must explicitly test Unicode, number serialization, omitted versus null fields, duplicate keys, and canonicalization interoperability. RFC 8785 does not remove the need to define the schema and permitted value domain.

### 4.2 Required identity and provenance pins

A verifier report MUST bind, at minimum:
- report schema ID, version, and schema digest;
- contract ID, version, and contract digest;
- obligation signature-module digest and transitive import-cone manifest digest;
- task ID, attempt ID, nonce, and exact evidence snapshot/input digests;
- verifier source commit and verifier executable/container image digest;
- Lean version, Lake manifest digest, dependency lock/manifest digests;
- replay tool identity, version, image/binary digest, and replay result digest;
- canonicalization profile and signature algorithm;
- signer key ID and signature;
- per-obligation wrapper result, proof state, axiom set, and audit result;
- build/replay exit status produced by the trusted execution environment;
- resource limits and timeout classification.

Version strings alone are not hermetic identity pins. Agent-supplied `exit_code` or “build passed” claims MUST be retained only as untrusted diagnostics. An admissible build exit code is generated by the Conductor-run execution in Mode B or by an independently authenticated verifier in Mode A.

### 4.3 Nonce state model

Nonce issuance and report acceptance are separate events. Each nonce is generated by the Conductor and bound at issue time to a task, attempt, verifier scope, contract digest, and expiry.

Permitted lifecycle:

| State | Meaning |
|---|---|
| ISSUED | Reserved and ledger-recorded; no report claimed |
| CLAIMED | A report has been received and bound to this nonce |
| ACCEPTED | The report passed all required checks |
| REJECTED | The received report failed a binding, integrity, or policy check |
| EXPIRED | The nonce is no longer eligible for a new report |

A nonce MUST NOT be rebound to another task, attempt, contract, verifier scope, or input set. At most one report may be ACCEPTED for a given (attempt_id, nonce). Duplicate or replayed submissions MUST be idempotently detected and recorded.

A rejected first submission MUST NOT silently permit an arbitrary replacement report. The contract must explicitly choose one of:
- terminal rejection of the attempt, requiring a new attempt and nonce; or
- a narrowly defined retry state with a new report identifier, bounded retry count, and explicit policy.

The default is terminal rejection and a new attempt. This prevents ambiguous “first report wins” behavior while avoiding an unspecified nonce-consumption rule that could be exploited for denial of service.

## 5. Key lifecycle and ledger ordering

### 5.1 Revocation boundary

Key validity is evaluated against the Conductor ledger's receipt ordering, not signer-controlled `issued_at`.

If a revocation event is committed at ledger sequence N:
- a report receipt committed at sequence less than N is evaluated under the key state effective at that earlier sequence;
- a report receipt committed at sequence N or later MUST NOT be accepted using the revoked key.

The ledger receipt sequence is authoritative for this decision. Wall-clock timestamps are retained for audit and operations but do not override sequence ordering.

Key creation, activation, rotation, revocation, and trust-store changes are append-only ledger events and require the specified HOTL authorization. The checkpoint and anchoring mechanism protecting the ledger ordering is part of this trust requirement.

### 5.2 Checkpoint anchoring

A hash chain without a protected head is not sufficient against a ledger writer capable of rewriting the chain. The ledger MUST periodically produce signed checkpoints containing at least:
- ledger identity and checkpoint sequence;
- terminal event digest;
- previous checkpoint digest;
- checkpoint creation metadata;
- checkpoint signer key ID and signature.

Checkpoints MUST be retained outside the write authority of the primary ledger service and externally anchored using an independently controlled append-only store, trusted timestamping service, or equivalent mechanism. The anchoring method, frequency, recovery process, and trust assumptions require an explicit deployment decision.

Separate checkpoint signing credentials are required. A ledger administrator must not be able to rewrite both the ledger and all independently retained anchors without detection.

## 6. Input binding and custody decisions

The verifier distinguishes these cases:

| Condition | Machine result | Reason |
|---|---|---|
| Required declared input bytes unavailable | INCONCLUSIVE | MISSING_EVIDENCE |
| Declared input bytes available but digest/size mismatch | REJECT | INTEGRITY_FAULT |
| Worker references an input not listed in the Task binding | REJECT | BINDING_VIOLATION |
| Duplicate input identity or conflicting duplicate role/digest | REJECT | BINDING_VIOLATION |
| Required input role omitted from a complete Task contract | REJECT | CONTRACT_VIOLATION |
| Custody verifier unavailable or times out | INCONCLUSIVE | INFRA_FAULT |
| Verified immutable bytes match the exact task binding | Continue evaluation | CUSTODY_VERIFIED |

The implementation MUST NOT silently deduplicate conflicting inputs. Exact set equality between task-declared input identities and verifier-consumed input identities is required, with contract-defined role multiplicity.

A missing object is not the same as an unlisted object: the former is unavailable evidence; the latter is a binding violation.

## 7. Machine verdict, failure taxonomy, and HOTL gate

### 7.1 Machine verdict set

The machine verdict is exactly one of:
- ACCEPT
- REJECT
- INCONCLUSIVE

PARTIAL is removed from the machine verdict set. If a worker produces incomplete output, that output may be retained as a typed, non-progressing partial-result record, but it is not a verdict and cannot be consumed as accepted evidence.

### 7.2 Deterministic failure taxonomy

| Failure class | Examples | Machine verdict | Default retry treatment |
|---|---|---|---|
| ARTIFACT_FAULT | Build failure, type mismatch, failed mandatory obligation, forbidden axiom | REJECT | New attempt only after correction |
| INTEGRITY_FAULT | Bad signature, digest mismatch, replay, unlisted/duplicate input | REJECT | Security event; new attempt after investigation |
| BINDING_FAULT | Wrong task/attempt/nonce/contract/scope | REJECT | New correctly bound attempt |
| POLICY_FAULT | Prohibited action or known failed mandatory policy | REJECT | Requires policy/authorization correction, not automatic retry |
| INFRA_FAULT | Verifier unavailable, timeout, missing toolchain image | INCONCLUSIVE | Controlled retry may be issued |
| MISSING_EVIDENCE | Required bytes/report/measurement absent | INCONCLUSIVE | Gather evidence or issue new attempt |
| NOT_EVALUATED | Required check not run or result unavailable | INCONCLUSIVE | Resolve reason before retry |

The taxonomy class, specific reason code, evidence references, and retry disposition MUST be recorded with every verdict. A REJECT is terminal for that attempt. A retry is a new attempt with a new attempt ID and nonce. INCONCLUSIVE never becomes ACCEPT by retry count or timeout.

### 7.3 Verdict function

The machine verdict MUST be reproducible from an immutable evidence snapshot and pinned inputs:

`V = f(E, C, P, L)`

where:
- `E` is the immutable evidence snapshot;
- `C` is the pinned contract and schema identity;
- `P` is the pinned policy identity;
- `L` is the relevant ledger state/sequence boundary, including key and authorization status.

No mutable external state may affect the verdict unless its exact value/version is captured in the evidence snapshot. The verdict record MUST identify all function inputs by digest and record the deterministic evaluator version.

### 7.4 Separate gate state

Technical verdict and authority state are separate. The gate state is derived from the machine verdict plus required HOTL decision records.

| Gate state | Meaning |
|---|---|
| BLOCKED_REJECT | Machine verdict REJECT |
| BLOCKED_INCONCLUSIVE | Machine verdict INCONCLUSIVE |
| PENDING | Machine verdict ACCEPT but required HOTL approval absent |
| APPROVED | Machine verdict ACCEPT and all required approvals valid |
| DENIED | Required human decision explicitly denied |
| EXPIRED | Required approval expired |
| REVOKED | Previously valid approval revoked |

A machine ACCEPT never independently authorizes progression. HOTL approval binds to the exact verdict record digest, ledger sequence, task/attempt, contract/policy digest, evidence snapshot digest, stage, embodiment scope (if any), conditions, approver identity, and expiry. The approver key is human-controlled.

Approval for one verdict instance, stage, embodiment, or contract version MUST NOT be inherited by another. Missing approval is PENDING, not INCONCLUSIVE. Expired, denied, or revoked authority blocks progression without rewriting the underlying technical verdict.

## 8. Acceptance mode policy

### 8.1 Contract-declared mode

The contract MUST declare one of:

- `signed_report`: accept a signed report from an independently controlled, pinned verifier after report and provenance verification;
- `conductor_reexecution`: Conductor executes the verification itself in the controlled environment;
- `both_required`: both independent signed report and Conductor re-execution are required.

The mode is a contract field, not operator discretion at execution time. A worker cannot downgrade it. Unknown mode values fail closed.

### 8.2 Mode use

Mode A / signed-report-only may be used for non-consequential informational flows such as draft analysis, lint, or exploratory lifting where the contract explicitly permits it. It MUST NOT alone produce an APPROVED HOTL-gated progression.

Mode B / Conductor re-execution is required for consequential HOTL-gated stages unless the contract explicitly specifies `both_required`. A contract may require both for especially sensitive transitions.

For ordinary reproducibility checks, independent hosts SHOULD run the same content-addressed, approved toolchain image and record independent provisioning/host identities. Different toolchain image digests are a separate cross-toolchain qualification experiment, not the default meaning of independent re-execution. Disagreement between independent runs yields INCONCLUSIVE plus an alert; it is not silently retried until agreement appears.

## 9. Policy evidence requirements

Every policy constraint MUST specify:
- `evidence_class`: permitted class of evidence;
- `verification_method`: how the evidence is checked;
- `decision_effect`: outcome when absent, invalid, contradictory, or out of scope.

Source scans may be used as lint but cannot establish design-level or operational properties by themselves.

| Example policy constraint | Evidence class | Verification method | Decision effect |
|---|---|---|---|
| No electronic SoftMax in KKA path | Formal pipeline specification plus design-review record; runtime trace if required by contract | Verify exact pipeline/path identity and reviewed design artifact; optional trace validation | Missing required evidence: INCONCLUSIVE; contradicted constraint: REJECT |
| No hardware/topology selection in an abstract stage | Task scope, design-state record, authorization record | Verify no embodiment binding/selection event occurred in that stage | Unauthorized selection: REJECT |
| No paid external simulation | Authorization and auditable execution/resource-use records | Verify authorization scope and execution accounting | Unauthorized paid/external execution: REJECT |
| Artifact identity and custody | Immutable bytes, digest, size, custody receipt | Re-hash on stage and read boundaries; exact task binding | Mismatch: REJECT; unavailable bytes: INCONCLUSIVE |
| Lean proof validity | Kernel-accepted wrapper and replay report | Pinned verifier and replay procedure | Invalid proof: REJECT; unavailable verifier: INCONCLUSIVE |

Policy evidence MUST be scoped to the exact task, attempt, contract, embodiment and stage as applicable. A static scan result cannot be promoted to formal or operational proof.

## 10. Simulation evidence disposition

Simulation outputs are divided into two explicit classes:

1. **INFORMATIONAL_SIMULATION** — retained for analysis and provenance, but excluded from the machine-verdict function and cannot establish a physical or qualification claim.
2. **VERDICT_SUPPORTING_SIMULATION** — may support a verdict only under a separate simulation-verification contract.

A verdict-supporting simulation contract must pin:
- model and solver identity, version and executable/container digest;
- model source and parameter digests;
- input geometry, netlist, workload, boundary conditions and configuration;
- numerical precision, convergence criteria and tolerances;
- uncertainty model and treatment of numerical/model error;
- run environment and resource provenance;
- independent validation or reproducibility requirement;
- explicit evidence class and permitted decision role.

A simulation result is not a measurement. It MUST NOT be labeled MEASURED or substituted for qualified physical evidence. A simulation-backed verdict is only a verdict about conformance to the simulation contract and its declared assumptions.

## 11. Required regression and adversarial tests

The following tests are specification requirements for implementation. None is claimed as currently implemented or passed.

### 11.1 Statement and replay
- wrapper accepted for exact pinned theorem type;
- theorem with expected name but wrong type rejected by kernel;
- missing theorem rejected;
- changed signature-module digest rejected;
- changed transitive import digest rejected;
- agent imports incompatible signature module and wrapper fails;
- signature module type-checks in isolation;
- wrapper elaboration timeout returns INCONCLUSIVE;
- replay timeout returns INCONCLUSIVE and identifies replay phase;
- replay tool digest/version mismatch rejected;
- forbidden axiom and `sorryAx` rejected;
- axiom output is deduplicated and order-normalized;
- missing axiom audit is INCONCLUSIVE, not empty-set PASS;
- signature-module mutation and non-vacuity tests exercise weakened/false variants.

### 11.2 Report and nonce
- JCS canonicalization test vectors, including Unicode and numeric edge cases;
- duplicate JSON keys rejected;
- report digest recomputation mismatch rejected;
- signature mismatch and algorithm downgrade rejected;
- agent-supplied build exit code ignored;
- report with wrong task, attempt, nonce, contract, or input digest rejected;
- duplicate report replay detected and idempotently recorded;
- second accepted report for same attempt/nonce rejected;
- nonce cannot be rebound;
- expired nonce rejected;
- terminal rejected submission requires new attempt/nonce under default policy.

### 11.3 Key and ledger
- revocation at sequence N rejects receipt at N and later;
- receipt before sequence N uses the prior key state;
- signer-controlled backdated `issued_at` cannot override ledger receipt sequence;
- trust-store changes require recorded HOTL authorization;
- ledger tampering detected against an independently retained checkpoint;
- checkpoint signature and external anchor mismatch halts verification;
- checkpoint recovery detects missing sequence or anchor.

### 11.4 Inputs, verdict, and HOTL
- missing declared bytes => INCONCLUSIVE;
- digest/size mismatch => REJECT;
- unlisted input => REJECT;
- duplicate input identity or conflicting role/digest => REJECT;
- verifier timeout => INCONCLUSIVE;
- artifact fault => REJECT;
- infrastructure fault => INCONCLUSIVE;
- machine ACCEPT without HOTL approval => PENDING;
- approval bound to wrong verdict digest or ledger sequence rejected;
- expired, denied, or revoked approval blocks progression;
- approval for one stage/embodiment cannot authorize another;
- Mode A cannot produce APPROVED HOTL progression;
- independent host disagreement => INCONCLUSIVE plus alert;
- informational simulation evidence cannot affect verdict;
- verdict-supporting simulation without required pins/uncertainty evidence => INCONCLUSIVE.

## 12. Residual risks and open decisions

1. **Semantic adequacy of formal obligations:** human review remains necessary; non-vacuity and mutation tests are partial safeguards.
2. **Conductor compromise:** key separation and independent anchoring reduce but do not eliminate systemic compromise risk.
3. **Replay-tool assurance:** exact guarantees and supported artifact formats must be validated for the selected Lean version.
4. **External anchor operations:** technology, frequency, retention, recovery, and independent custody remain deployment decisions.
5. **Mode B independence:** host independence and shared toolchain identity need a concrete threat model and test.
6. **Simulation assurance:** the model/solver verification contract must be separately designed before simulation can support a verdict.
7. **Canonicalization interoperability:** JCS profile and schema constraints require implementation test vectors and independent implementation comparison.
8. **Nonce denial-of-service policy:** default terminal rejection is conservative; any retry exception must be explicit and bounded.
9. **Human approval semantics:** approver identity, delegation, key recovery, and emergency revocation require a separate human-authority policy.

## 13. Relationship to parent specification and M0

This document refines the parent architecture's trust and verdict sections. It does not silently rewrite the parent document or the M0 schema. The M0 envelope schema and validator remain a separate workstream.

Before M0 or any later implementation is considered accepted, its schemas and semantic checks must be reconciled with this refinement, including:
- machine verdict versus gate-state separation;
- nonce lifecycle and replay rules;
- complete verifier report pins and canonicalization;
- policy evidence metadata;
- ledger sequence and key revocation semantics;
- simulation evidence classification.

JSON Schema validity alone cannot establish these semantic properties. No M0 acceptance is claimed here.

## 14. Acceptance criteria for this specification refinement

This refinement is ready for human design review only when:
- the parent architecture's conflicting statements are identified for explicit replacement;
- the trust-flow diagram and prose agree;
- all verdict and gate states are defined without circular dependencies;
- every failure class has deterministic decision and retry semantics;
- every policy constraint has an evidence class and verification method;
- all cryptographic byte coverage and identity pins are unambiguous;
- residual risks and unresolved decisions remain explicit.

Passing this document review does not mean implementation-ready, security-certified, CI-qualified, or production-approved. Implementation requires separate code, adversarial fixtures, CI evidence, and human acceptance.

## 15. Governing statement

> Worker claims are inputs to verification, not evidence of correctness.
>
> A kernel-accepted proof establishes conformance to a pinned proposition, not the adequacy of that proposition.
>
> A machine ACCEPT is not human authorization.
>
> No consequential transition occurs without an identified evidence snapshot, a deterministic verdict, and the required scoped HOTL decision.
