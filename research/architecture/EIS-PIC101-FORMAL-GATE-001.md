# EIS-PIC101-FORMAL-GATE-001

**Status:** DRAFT / BUILD NOT YET OBSERVED  
**Parent work:** PR #155 — PIC101 formal intent and SiEPIC preparation  
**Scope:** Abstract component/port graph contract only

## Gate objective

Before any scripted layout generation, compile the PIC101 intent model with the repository-pinned Lean toolchain and prove that the abstract input component is connected to the abstract output component through declared component-to-component connections.

This gate is deliberately separate from PDK execution and physical design.

## Contract refinements

The initial draft's port-to-port reachability relation was insufficient: an optical path passes through components, and a component's internal port behavior is represented by its component model, not by an external wire edge. The refined model therefore defines:

- Unique component and port identifiers.
- Port ownership by a declared component.
- Direction- and optical-type-compatible connection endpoints.
- No connection whose two endpoints are owned by the same component.
- Explicit input/output boundary ports and directions.
- A directed component-edge relation induced by each declared connection.
- Transitive component reachability from the declared input component to output component.
- An explicit two-arm passive-MZI graph fixture and a reachability theorem proof candidate for one declared route through arm A.

The connectivity theorem proves only graph reachability under the declared component abstraction. It does not prove that an abstract coupler or waveguide has a valid physical internal transfer path. That requires a separately versioned component model contract.

## Lean project and CI

- Lean toolchain pinned to leanprover/lean4:v4.36.0.
- Standalone Lake package under formal/EIS/PIC101.
- No Mathlib or third-party Lean dependencies.
- Dedicated GitHub Actions workflow builds this package in isolation.
- Workflow uses read-only repository permissions and disables the GitHub build cache for the build invocation.

The workflow has been committed to the PR branch. A passing workflow run against the latest branch head has **not yet been observed**; therefore no Lean compilation or CI PASS is claimed.

## Known residual work

1. Prove the complete GraphWellFormed mziIntent proposition, not merely the boundary reachability sub-obligation.
2. Add negative Lean fixtures for duplicate IDs, orphan ports, reversed directions, incompatible optical types, self-component connections, and disconnected boundaries.
3. Confirm that the JSON intent fixture and Lean fixture are generated from or checked against one canonical representation; they are currently parallel authored artifacts.
4. Obtain a passing hosted build on the exact PR head and record the run ID, commit SHA, Lean version, and Lake manifest digest.
5. Only after those checks, run a headless KLayout/SiEPIC import-and-version smoke test in a separate, least-privilege workflow.

## Explicit non-claims and authorization boundary

This contract does not establish PDK compatibility, KLayout/SiEPIC runtime compatibility, DRC, LVS, geometry, optical spectrum, insertion loss, extinction ratio, thermal behavior, manufacturability, foundry acceptance, or measured performance.

No PDK package has been installed or executed by this change. No layout has been generated. No optical simulation, paid compute, foundry submission, fabrication, tape-out, physical measurement, or external service is authorized.

The PR remains draft and unmerged. A CI build, once observed, will establish only successful compilation of this abstract Lean package.
