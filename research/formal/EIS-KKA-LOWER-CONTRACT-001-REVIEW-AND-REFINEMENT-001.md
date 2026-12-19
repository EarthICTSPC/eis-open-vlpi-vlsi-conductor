# EIS-KKA-LOWER-CONTRACT-001 — Review and Refinement

**Artifact:** EIS-KKA-LOWER-CONTRACT-001-REVIEW-AND-REFINEMENT-001  
**Schema proposal:** v0.2.0 (supersedes the supplied v0.1.1 proposal; not yet normative)  
**Status:** DRAFT / NOT CI-QUALIFIED  
**Parent:** EIS-KKA-LIFT-CONTRACT-001; EIS-DATAFLOW-LOWERING-CONTRACT-001; EIS-LEAN-OBLIGATION-TRACING-001

## 1. Decision

Grok's review identifies useful improvements: explicit stage gates, policy uniformity, stronger custody receipts, PhysLib identity checking, typed error-bound evidence, and deterministic quarantine rules.

The supplied v0.1.1 JSON is **not ready for Conductor acceptance** without further changes. In particular, it hard-codes a VRT/REDS4 workload and pinned VRT module path. That conflicts with the current EIS direction: define the video problem and formal application contract independently of VRT, then explore Tian-inspired KKA independently. It would also bind this lowering contract to a third-party non-commercial source whose commercial R&D rights remain uncleared. No VRT source access is authorized.

The proposed v0.2.0 is therefore workload-neutral. A workload is bound by immutable EIS workload/specification references and digests; an optional external-source reference must carry its own rights/custody status and cannot silently become a required dependency.

## 2. Findings on the Grok proposal

| Finding | Disposition |
|---|---|
| Stage → authorization mapping is implicit | Accept. Define a normative matrix and require the result to report each gate evaluation. |
| Restore hardware/topology and quarantine policy flags | Accept with precise names. Preserve `forbid_hardware_or_topology_selection=true`; distinguish binding to an already approved embodiment from selecting a new one. |
| Custody timestamp and verifier identity | Accept. Required for VERIFIED receipts; optional for unresolved receipts. |
| PhysLib candidate hash match | Accept, but use tri-state PASS / FAIL / NOT_EVALUATED. A boolean false conflates mismatch with no check. |
| Error-bound epistemic tag | Accept, but attach the tag and evidence reference to the error-bound result itself, not to an unrelated sibling field. |
| Telemetry non-null + MEASURED from SIM_TRACE onward | Reject as written. Simulation is SIMULATED, not MEASURED. Software quality metrics, simulated telemetry and instrument measurements need distinct evidence classes and evidence references. Require non-null values only for metrics declared mandatory by the stage/profile. |
| Quarantine forced by unverified custody or missing authorization | Accept as a Conductor invariant. JSON Schema alone cannot robustly enforce every cross-object rule; the independent gate must enforce it. |
| Unresolved obligations as free-form strings | Replace with stable obligation IDs and explicit origin (upstream lift or lowering contract). |
| Keep the VRT workload constants | Reject. They contradict the current architecture-neutral application-first direction and rights boundary. |

## 3. Normative stage-gate matrix (proposal)

The result reports both `requested_lowering_stage` and `completed_lowering_stage`. The latter cannot exceed the former and is not inferred from output filenames.

| Requested stage | Required authorization | Permitted work | Explicitly not authorized |
|---|---|---|---|
| `SCHEDULE_BINDING` | `g1_execution_approved` | Bind a verified abstract schedule and identities | Runtime execution, hardware selection |
| `LAYOUT_GENERATION` | G1 + `embodiment_binding_approved` | Generate an artifact for an already approved, identified embodiment | Selecting a new topology, foundry release |
| `SIM_TRACE` | G1 + embodiment binding; paid simulation remains false | Analyze existing traces or run only separately permitted no-cost/local deterministic checks | Paid external simulation, GPU/physical execution unless separately authorized |
| `FAB_PACKAGE` | G1 + embodiment binding + `fab_release_approved` | Assemble a quarantined handoff package for review | Tapeout, foundry submission, fabrication, device control |

**Important:** `fab_release_approved` is permission to prepare the specifically scoped package, not permission to submit it or fabricate. Those actions require separate explicit authorization. `paid_sim_approved` remains hard false in this contract version. A future paid-simulation contract would require a separate version and explicit authorization model.

The gate matrix is policy, not a self-assertion by the worker. The Conductor evaluates the requested stage and records which checks it actually performed.

## 4. Contract invariants

### 4.1 Input identity and provenance
- Bind `upstream_lift_ref` by task ID, candidate ID, manifest digest and candidate content digest.
- Bind workload context to EIS-authored workload/specification IDs and SHA-256 digests. Do not require VRT, REDS4, a transformer, attention, matrix multiplication, SoftMax, Tian's 10×1 demonstration or any fixed optical topology.
- Keep source provenance and rights/custody status explicit for optional external inputs.
- A PhysLib candidate identity mismatch is a hard rejection; an unperformed comparison is NOT_EVALUATED and cannot pass.

### 4.2 Authorization and policy
- Policy constraints remain explicit and fail closed.
- `forbid_hardware_or_topology_selection=true` prohibits the worker from choosing an embodiment. `embodiment_binding_approved` only permits using an already approved embodiment whose immutable identity is supplied.
- `paid_sim_approved=false` and `forbid_paid_external_sim=true` are fixed in v0.2.0.
- An unmet stage gate means the stage is not authorized. The result is INCONCLUSIVE if work was not attempted; an attempted prohibited action is REJECTED and must be quarantined.

### 4.3 Custody
A receipt records role, artifact identity/path, expected and observed hash/size, manifest digest, outcome, verifier identity and UTC timestamp.
- VERIFIED requires matching non-null expected/observed hashes and sizes, verifier identity and timestamp.
- UNPINNED is not VERIFIED and forces quarantine for any dependent output.
- MISSING or MISMATCH forces quarantine and normally REJECT when a required artifact is known to be missing or substituted.
- If a stage has no external or staged inputs, an empty receipt array is valid only when the task explicitly declares that no custody-controlled inputs are required.

### 4.4 Equivalence and error evidence
- Schedule identity, PhysLib candidate identity and error-bound preservation are separate checks.
- Each check has PASS / FAIL / NOT_EVALUATED. Boolean false is not used to represent both failure and absence of evidence.
- Error-bound evidence includes a numeric bound when available, unit/metric, epistemic tag and evidence reference. A Lean-checked symbolic inequality is not a measured physical bound.
- A known failed equivalence check is REJECT; a not-evaluated check is INCONCLUSIVE.

### 4.5 Telemetry
- Every metric is tagged SOURCE_REPORTED, ASSUMED, DERIVED, UNKNOWN, SIMULATED or MEASURED; the v1 EIS epistemic vocabulary may be extended with SIMULATED for telemetry, or simulation evidence may be represented separately. This schema uses the existing five tags plus a distinct `evidence_class` field to avoid silently reclassifying SIMULATED as MEASURED.
- MEASURED requires a traceable measurement artifact and declared boundary/instrument provenance.
- SIMULATED requires a simulator/configuration/model identity and result artifact.
- Null is permitted when not evaluated. Stage-specific required metrics belong in a versioned workload/service profile, not as blanket requirements on every lowering task.

### 4.6 Quarantine
The Conductor must set result-level `quarantined=true` and every affected output's `quarantined=true` if:
- any required custody receipt is not VERIFIED;
- any required authorization gate is not PASS;
- any required identity/equivalence check is FAIL or NOT_EVALUATED;
- the output depends on an unpinned input or unresolved upstream obligation;
- the output is a layout/fab bundle without complete approved embodiment identity and custody.

Schema shape validation is necessary but not sufficient; cross-field and dependency-aware checks are implemented by the Conductor.

## 5. Deterministic decisions

| Decision | Conditions |
|---|---|
| ACCEPT | Schema-valid; digests and identities match; all required stage gates PASS; custody requirements VERIFIED; KKA-path policy check PASS; all required equivalence checks PASS; no quarantined output; evidence tags and references valid. |
| REJECT | Prohibited SoftMax in the declared KKA path; attempted unauthorized hardware/topology selection, paid external simulation or fab submission; hash/size/identity mismatch; prohibited axiom/policy violation; known failed required equivalence. |
| INCONCLUSIVE | Missing/unpinned custody, missing authorization, unperformed check, partial stage, unknown KKA-path policy, or unresolved required upstream obligation without evidence of a prohibited action. |

`PARTIAL` may be used only when the task explicitly permits a partial deliverable and the result is quarantined; it is not a synonym for ACCEPT.

## 6. Relationship to upstream lifting and obligation tracing

Every unresolved obligation is a stable ID plus origin:
- `UPSTREAM_LIFT` with an obligation ID from EIS-KKA-LIFT-CONTRACT-001; or
- `LOWERING` with a lowering-specific obligation ID.

The lowering result must carry the exact upstream manifest digest and PhysLib candidate digest. The obligation trace from EIS-LEAN-OBLIGATION-TRACING-001 supplies proof-state evidence; it does not itself authorize a lowering stage or certify physical truth.

## 7. Validation and implementation sequence

1. Freeze the workload-neutral schema and validate JSON Schema syntax.
2. Add positive and negative fixtures for each stage and gate combination.
3. Add semantic Conductor checks for cross-field invariants (quarantine, custody, gate matrix, digest equality, stage monotonicity).
4. Verify no VRT/REDS4 dependency is required by the neutral path.
5. Connect upstream lift and obligation-trace artifacts by exact digest.
6. Only after these tests pass, consider a separate implementation PR for a deterministic gate evaluator.

## 8. Non-claims and authorization boundary

This draft does not prove KKA equivalence, select a topology or foundry, generate a physical layout, run simulation, access VRT/REDS4 assets, use GPU/paid compute, contact a foundry, submit a fab package or authorize fabrication. No PR is merged.
