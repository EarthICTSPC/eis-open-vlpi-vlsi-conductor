# EIS-PIC101-FORMAL-GATE-001

**Status:** DRAFT / FORMAL GATE BLOCKED — BUILD NOT PASSED  
**Parent work:** PR #155 — PIC101 formal intent and SiEPIC preparation  
**Scope:** Abstract component/port graph contract only

## Gate objective

Before any scripted layout generation, compile the PIC101 intent model with the repository-pinned Lean toolchain and prove that the abstract input component is connected to the abstract output component through declared component-to-component connections.

This gate is deliberately separate from PDK execution and physical design.

## Contract refinements

The refined model defines:

- Unique component and port identifiers.
- Port ownership by a declared component.
- Direction- and optical-type-compatible connection endpoints.
- No connection whose two endpoints are owned by the same component.
- Explicit input/output boundary ports and directions.
- A directed component-edge relation induced by each declared connection.
- Transitive component reachability from the declared input component to output component.
- An explicit two-arm passive-MZI graph fixture.
- Proof candidates for boundary reachability and the full `GraphWellFormed mziIntent` proposition.

The connectivity theorem proves only graph reachability under the declared component abstraction. It does not prove that an abstract coupler or waveguide has a valid physical internal transfer path. That requires a separately versioned component model contract.

## CI observations

The workflow runs against commit `83ebd6eecdd70386194662f6c2d0f93cce9336e5`:

- Push run #10: `50566378534` — **FAILURE**.
- Pull-request run #11: `50566382806` — **FAILURE**.
- Both failed in the initial `lean-action` invocation because it required `lake-manifest.json` before the workflow's later `lake update` step. The manifest step and build step were skipped.
- The runner did install and report Lean 4.36.0 successfully.
- Therefore these runs provide **no Lean source compilation result** and no theorem kernel-acceptance evidence.

The workflow has been corrected to bootstrap the pinned toolchain with elan, run `lake update`, verify and hash the generated manifest, and then run `lake build` directly. The corrected workflow still requires a new hosted run against the exact updated PR head.

## Known residual work

1. Obtain a successful Lean 4.36.0 build on the exact PR head and record the run ID, commit SHA, toolchain version, and Lake manifest digest.
2. Confirm the full `GraphWellFormed` proof is accepted by Lean's kernel; the source proof candidate has not yet been compiled.
3. Add negative formal fixtures for duplicate IDs, orphan ports, reversed directions, incompatible optical types, self-component connections, and disconnected boundaries.
4. Confirm that the JSON intent fixture and Lean fixture are generated from or checked against one canonical representation; they are currently parallel authored artifacts.
5. Only after all formal gates pass, consider a headless KLayout/SiEPIC import-and-version smoke test in a separate, least-privilege workflow.

## Explicit non-claims and authorization boundary

This contract does not establish PDK compatibility, KLayout/SiEPIC runtime compatibility, DRC, LVS, geometry, optical spectrum, insertion loss, extinction ratio, thermal behavior, manufacturability, foundry acceptance, or measured performance.

No PDK package has been installed or executed by this change. No layout has been generated. No optical simulation, paid compute, foundry submission, fabrication, tape-out, physical measurement, or external service is authorized.

The PR remains draft and unmerged. A successful Lean build would establish compilation of this abstract Lean package only; it would not by itself establish all four engineering gates.
