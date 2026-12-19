# EIS Lean Obligation Tracing Contract (Research Draft)

**Artifact:** EIS-LEAN-OBLIGATION-TRACING-001  
**Status:** DRAFT / NOT CI-QUALIFIED  
**Toolchain target:** Lean 4.36.0  
**Parent context:** EIS-KKA-LIFT-CONTRACT-001; PR #146 provides a current independent video/KKA Lean project used as a diagnostic case.

## 1. Purpose

Define a deterministic, machine-readable record connecting each named formal obligation to its source/specification anchor, stable Lean declaration, epistemic status, build and kernel evidence, transitive axiom dependencies, unresolved blockers, policy checks, and exact source/toolchain/dependency/report digests.

This is an evidence protocol, not a theorem prover and not a claim that a successful build validates physical assumptions.

## 2. Correction to the Issue #117 reference

Issue #117 is titled **“Research workstream: dataflow semantics and compiler lowering.”** It is not itself the nodup_append_singleton defect.

The Issue #117 discussion records that the nodup_append_singleton repair was handled separately in PR #115. A December 16 execution record reports a Lean 4.36.0 build pass and an axiom inventory [propext, Quot.sound] for that earlier formal-methods slice, while retaining NEEDS_FOLLOWUP for open token-ID uniqueness and multiset conservation obligations.

Therefore:
- Do not label an obligation BLOCKED_BY_ISSUE merely because it relates to Issue #117.
- A blocker reference must identify the exact open issue/PR, exact diagnostic, affected declaration(s), and evidence that the current build still depends on it.
- The PR #115 record is historical evidence for its own branch/commit only. It does not prove the current PR #146 module builds.
- A known local syntax, elaboration, dependency, or compiler error is SORRY_OR_OPEN / build failure as applicable—not an external issue blocker.

## 3. State model

### Epistemic status

SOURCE_REPORTED, ASSUMED, DERIVED, UNKNOWN, MEASURED.

MEASURED is reserved for traceable empirical artifacts. A Lean theorem cannot upgrade an empirical premise to MEASURED.

### Proof treatment

PROVED_KERNEL, AXIOMATIZED_ASSUMED, SORRY_OR_OPEN, BLOCKED_BY_ISSUE.

These are obligation-level classifications, not synonyms for build status:
- PROVED_KERNEL: declaration exists in the successful build, its proposition matches the registered statement, and its transitive axiom set is within the contract allow-list with no sorryAx.
- AXIOMATIZED_ASSUMED: the proposition is explicitly introduced as an allowed assumption with a named source and policy authorization. It must not be presented as kernel-proved.
- SORRY_OR_OPEN: the obligation has no accepted proof, has sorry/admit, or cannot be classified due to a local proof/build failure.
- BLOCKED_BY_ISSUE: only when the external blocker criteria in §2 are satisfied.

### Build and audit status

Build status is independently one of NOT_RUN, PASS, FAIL. Axiom audit is independently NOT_RUN, PASS, FAIL, or SKIPPED.

A failed build forces the axiom audit to SKIPPED; it does not permit axiom_audit_passed=true, nor a fabricated zero sorry_count. Use null for metrics that were not produced.

## 4. Lean mechanisms and limits

1. #print axioms <declaration> is useful for human-readable transitive dependency inspection.
2. The CI axiom audit must inspect declarations from the compiled environment, not only grep source text. Source scanning for sorry/admit is supplementary.
3. sorryAx is always disallowed in a PROVED_KERNEL declaration.
4. The allow-list is policy-versioned. Do not assume one universal standard set: EIS's prior execution record explicitly accepted [propext, Quot.sound]; another theorem may legitimately expose Classical.choice if policy permits it. Every non-kernel axiom must be disclosed.
5. Lean trace classes and elaborator traces are diagnostic logs, not stable proof evidence. Retain them only as optional troubleshooting artifacts.
6. Compiler success does not establish that calibration, noise, physical error bounds, detector models, application-quality predicates, or measured premises are true.

## 5. Deterministic tracing pipeline

1. Resolve and verify the immutable input set: spec digest, source commit, Lean toolchain, lake-manifest.json digest, policy version.
2. Validate that every required obligation has a unique ID, nonempty statement_ref, and a stable Lean declaration reference.
3. Run the explicit Lake target under the pinned toolchain; capture command, exit code and complete log digest.
4. Only after a successful build, run the axiom audit against the compiled root module and record the complete declaration-to-axiom inventory.
5. Count source sorry/admit occurrences and compiled sorryAx dependencies separately. Do not conflate counts.
6. Classify each obligation using build, declaration lookup, theorem statement match, transitive axiom inventory, declared assumptions and blocker evidence.
7. Emit a JSON trace artifact. Hash the artifact and all referenced evidence.
8. The Conductor independently validates the trace against the task's declared policy and input digests. The worker must not self-accept.

## 6. Gate rules

- ACCEPT: all required obligations are PROVED_KERNEL or explicitly permitted AXIOMATIZED_ASSUMED; every required theorem statement matches its registered anchor; build and audit pass; all digests match; policy checks pass.
- PARTIAL: build and audit pass but one or more noncritical obligations remain open under an explicitly partial task contract.
- INCONCLUSIVE: build/audit not run, skipped, evidence missing, or external blocker status not established.
- REJECT: a prohibited axiom, sorryAx, unauthorized assumption, theorem/statement mismatch, digest mismatch, or policy violation is detected.

A build failure is not an axiom-audit pass. Do not set sorry_count=0 unless the relevant source scan and compiled-environment audit actually ran.

## 7. Policy linkage

Policy checks must be attached to the specification/contract, not inferred from theorem names:
- no electronic SoftMax in the declared KKA path;
- no fixed photonic topology or hardware constants unless explicitly part of the selected contract;
- no inference from a Lean proof to measured physical performance;
- no promotion of ASSUMED/UNKNOWN physical premises to proven or measured status.

Static scans may flag suspicious references, but they cannot establish semantic absence on their own. The policy checker must operate on a declared path/graph and fail closed on unresolved references.

## 8. Current diagnostic case: PR #146

At head 9e0c69a1c20ad55c74dbc494636ed23abbed93eb, the hosted PR workflow ran on merge commit f0c86b26ae3749af342e1bec6662bc6176ea09f6.

Observed result:
- lake build EISVideoKKA: FAIL.
- Axiom audit: SKIPPED because the build step failed.
- The log reports an invalid declaration involving Real.instRepr at Field's deriving Repr, parser failure at the finite sum, and a noncomputable real division definition in calibratedReadout.
- No PROVED_KERNEL status is assigned from this run. sorry_count and axiom inventory are unavailable, not zero.

These are local source/build diagnostics. Immediate repair candidates are to remove or replace the Repr derivation, open the appropriate big-operator scope for the finite sum, and mark the real-division readout definition noncomputable. Each repair requires a fresh clean CI build before any axiom claim.

## 9. Non-goals

This artifact does not:
- claim the EIS-KKA-LIFT-CONTRACT-001 schema has already been found or fully integrated;
- assert that PR #146 is the same formalization as the original lifting contract;
- prove optical physics, calibration truth, noise bounds, video quality or energy efficiency;
- select a VRT mapping, Tian topology, or hardware embodiment;
- authorize paid compute, simulation, data acquisition, foundry access or fabrication.

## 10. Next implementation gate

After PR #146 compiles cleanly, add stable obligation IDs and statement anchors to the relevant Lean declarations, then emit a compiled-environment axiom inventory and machine-readable result artifact. Keep the classifier and Conductor gate separate from the Lean worker. Do not add proofcheck or a third-party auditor until its exact toolchain compatibility, semantics and output contract have been independently verified.
