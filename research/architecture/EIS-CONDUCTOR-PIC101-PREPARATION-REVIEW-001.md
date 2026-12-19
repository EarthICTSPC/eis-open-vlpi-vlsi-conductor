# EIS-CONDUCTOR-PIC101-PREPARATION-REVIEW-001

**Status:** Review findings and source pin proposal; no implementation qualification.  
**Reviewed:** PR #153 MachineVerdict contract; PR #154 adversarial matrix and PIC 101 pilot intent.  
**Decision:** Suitable to proceed with a synthetic pilot specification, but not suitable for production verdict authority or physical-design acceptance.

## 1. PR #153 review — MachineVerdict contract

### Positive findings
- Correctly excludes worker claims from verdict authority.
- Separates machine outcome from HOTL promotion.
- Uses explicit nonce lifecycle and sequence-based revocation.
- States the checkpoint-before-verdict ordering requirement.
- Correctly treats JSON Schema as structural validation only.
- Labels synthetic signatures, anchors, and receipts as unauthenticated.

### Required clarifications before implementation
1. **Schema/document alignment:** maintain one normative field vocabulary. The current schema uses `ledger_evidence`, `kernel_evidence`, `HOTLGateRecord`, and fields such as `checkpoint_sequence`, while the initial user proposal used `ledger_snapshot`, `trusted_kernel_checks`, and different signature names. The current contract document mostly follows the schema, but add automated schema-to-fixture and schema-to-document consistency checks before implementation.
2. **Verdict sequence vs checkpoint:** enforce `checkpoint_sequence < ledger_sequence` semantically. JSON Schema cannot compare fields.
3. **Signed payload definition:** explicitly define domain separation, canonical payload fields, byte encoding, and whether `signed_payload_digest` itself is signed or merely recorded. Never sign a self-referential payload.
4. **Ledger snapshot authenticity:** define proof of completeness through sequence N, consistency/fork detection, and the external anchor protocol. A checkpoint digest and anchor reference are identifiers, not proof.
5. **Nonce atomicity:** define the linearizable transition and concurrency semantics for CLAIMED/ACCEPTED/REJECTED; bind the accepted report digest exactly once.
6. **Kernel provenance:** bind the replay receipt to the exact Lean version, Lake manifest, compiler/runtime, checker binary, signature module, and transitive import cone. A matching digest pair supplied in the same record is not independently recomputed evidence.
7. **Axiom policy:** distinguish kernel-derived axiom inventory from an allowlist; pin allowlist semantics and reject unknown axioms. Non-vacuity receipts need their own trusted method and proposition binding.
8. **HOTL record:** require authenticated identity, decision, scope, evidence snapshot, contract/policy context, expiry, and revocation state. The current schema correctly avoids the earlier boolean-only authorization design.

**Disposition:** contract draft is a good design baseline; no production trust claim or evaluator implementation is authorized by this review.

## 2. PR #154 review — adversarial matrix

The 30 cases cover the core forgery classes and make the REJECT/INCONCLUSIVE distinction explicit.

Required refinement before executable tests:
- Define precedence when multiple conditions coexist. Integrity/policy violations should dominate; otherwise unavailable trusted infrastructure yields INCONCLUSIVE.
- Clarify MV-005: equality of expected and observed digest strings is not enough; independently retrieve and recompute the import cone from pinned artifacts. Missing artifacts/provenance is INCONCLUSIVE; authenticated mismatch is REJECT.
- Clarify MV-020: a checkpoint proven to be a rollback/fork is REJECT; freshness that cannot be established is INCONCLUSIVE.
- Clarify MV-028: invalid HOTL authorization blocks promotion; it does not rewrite an already-issued machine verdict.
- Keep cryptographic test doubles explicitly synthetic and prevent them from being accepted by production adapters.

**Disposition:** matrix suitable as a test-design checklist, not yet a test oracle until the reason-code registry and precedence rules are frozen.

## 3. SiEPIC PDK license and source review

### Source pins observed
- `SiEPIC/SiEPIC_EBeam_PDK` branch `master` commit: `363fbb52eefa8669100499ab531d3fe7befc4867` (2026-02-13).
- `SiEPIC/SiEPIC-Tools` branch `main` commit: `2fe876ae8748289b48db628aece3a6bd759de059` (2025-10-10).

These are proposed immutable source pins, not a claim that the two repositories are proven mutually compatible. Compatibility must be demonstrated by a reproducible install and smoke test.

### License
- Both repositories contain a `LICENSE.md` with MIT license text.
- PDK license file blob: `e5d16d71c2ff1f40c393ef23a2e01cb850aa9a4d`.
- SiEPIC-Tools license file blob: `e5d16d71c2ff1f40c393ef23a2e01cb850aa9a4d`.
- Preserve copyright/license notices in any copied or modified portions.
- This is a repository-level license review only. It is not a complete third-party notice audit of every bundled dependency/model/example. Avoid importing bundled commercial simulator models or third-party subtrees until their individual terms are reviewed.

### Technical suitability
- PDK README identifies KLayout 0.29+.
- PDK `klayout/pyproject.toml` at the pinned source identifies package version 0.4.53, Python >=3.8, and dependencies `SiEPIC>=0.5.20`, `numpy`, and `packaging`.
- PDK README documents MZI test structures and waveguide generation examples.
- PDK scripting example imports `pya` and SiEPIC runtime modules; this is evidence that headless execution must be validated rather than assumed.
- SiEPIC-Tools includes a scripted-layout GitHub workflow; use it as a reference for a headless route, not as proof that our selected PDK/tool versions are compatible.

### Pilot dependency boundary
Use only:
- KLayout core/layout database and scripted API;
- SiEPIC-Tools functionality strictly needed for layout generation and connectivity verification;
- SiEPIC EBeam PDK passive waveguide, splitter/combiner and grating-coupler cells if the smoke test confirms they are available at the pinned versions.

Exclude from the first pilot:
- Lumerical/INTERCONNECT integration and commercial model files;
- paid circuit/FDTD simulation;
- external foundry submission or fabrication;
- measurement data and process claims.

## 4. PIC 101 scope correction

For the first Conductor exercise, prefer an **MZI topology graph** with two abstract 2x2 couplers and two waveguide arms. Grating couplers are optional boundary fixtures, not necessary to test the core topology. This reduces dependence on process-specific I/O cells and keeps the first formal obligations generic.

The first Lean contract should prove only:
- unique component and port identifiers;
- every edge endpoint references an existing port;
- each port has exactly one direction and component owner;
- edge endpoints have compatible optical port types/directions;
- declared input/output boundary ports exist and are unique;
- the graph is connected between the declared input and output (only if the chosen graph model includes the full path);
- path-length target is a parameter/constraint record, not a claim about realized geometry.

Lean must not claim DRC, optical performance, manufacturability, or process compatibility. Those belong to independently generated and verified physical artifacts.

## 5. Execution gate

Before first generation:
1. Freeze this intent and Lean contract.
2. Verify KLayout version and SiEPIC package installation in an isolated environment.
3. Demonstrate a headless import/version smoke test.
4. Generate a tiny passive MZI layout in a disposable pilot workspace.
5. Re-run generation and compare normalized layout/source manifests for determinism.
6. Run only the PDK's documented functional connectivity checks and rule deck after validating their scope.
7. Keep the whole exercise synthetic/reference-only; no fab handoff or external submission.

No package was installed, no code was executed against the PDK, no layout was generated, and no simulation or measurement was run in this preparation step.
