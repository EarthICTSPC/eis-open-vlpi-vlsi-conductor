# EIS-TIAN-KKA-G0-CLAUDE-LEAN4-001 — Claude / Lean 4 Independent Formalization Handoff

**Status:** DRAFT / NOT DISPATCHED  
**Role:** Independent formalization and review participant  
**Parent:** EIS-SPECIALIST-PLUGIN-ARCHITECTURE-001  
**Target:** G0 software-gate mathematics only  
**Repository:** EarthICTSPC/eis-open-vlpi-vlsi-conductor

## 1. Assignment

Act as an independent Lean 4 formalization and review specialist for EIS's Tian KKA G0 software gate.

Start with these canonical files on the target commit:
- `docs/02-architecture/EIS-KKA-001-Interference-Operator-and-Physical-Response-Contract.md`
- `docs/learning-path/tian/TIAN-451-INTERFERENCE-IS-ALL-YOU-NEED.md`
- `docs/architecture/EIS-SPECIALIST-PLUGIN-ARCHITECTURE-001.md` (this specification)

Do not assume any unprovided tensor semantics. The KKA contract explicitly says its scalar primitive is specified but full tensor-level KKA attention remains blocked pending a separate versioned contract.

## 2. Questions to answer before coding

1. Which algebraic identities are fully determined by the current contract?
2. Which definitions require a new EIS decision (tensor axes, reductions, normalization, encoding, nonlinear response)?
3. Under what precise hypotheses is `(Q Kᴴ) V = Q (Kᴴ V)` valid?
4. Which parts of the proposed KKA second step violate the linearity hypothesis, if any? Do not assume; show the dependency on the actual operator definition.
5. Can the ideal scalar cross-term identity be formalized without implying any physical device response?
6. What is the smallest Lean vocabulary that proves the supported results without introducing premature abstractions?

Return a blockers table before proposing a full formal model.

## 3. Required Lean work

Subject to the above audit:
- formalize the scalar ideal interference/cross-term identity for the declared complex-field convention;
- formalize conjugation and phase-related invariants where useful and correctly typed;
- formalize finite-dimensional linear-map reassociation under explicit types and linearity assumptions;
- provide a small counterexample showing reassociation is not licensed for a nonlinear second-stage operator (if a concrete operator is supplied; otherwise state the missing definition rather than inventing one);
- expose factor-of-two and real/complex representation conventions explicitly;
- do not assert SoftMax equivalence or non-equivalence from matrix rank alone.

Use the Lean version pinned by the current EIS project. If the repo pin differs from your environment, report the mismatch; do not silently upgrade the project.

## 4. Required deliverables

- Lean source files and any minimal project configuration needed to reproduce them;
- a concise design note mapping each definition/theorem to the EIS contract;
- theorem inventory with assumptions and dependencies;
- explicit list of `sorry`, axioms, `unsafe`, noncomputable declarations, and any unproved obligations (zero occurrences is a valid report);
- compile/test output with exact Lean version and command;
- independent reviewer report with forced findings, unresolved definitions, and counterexamples;
- commit SHA or patch digest. Do not merge.

## 5. Evidence classification

Label each result:
- PROVED_KERNEL (only if checked by the pinned Lean kernel in the stated project);
- AXIOMATIZED_ASSUMED;
- SORRY_OR_OPEN;
- BLOCKED;
- NOT_RUN.

A locally compiling proof is not equivalent to a passing hosted EIS CI run. If hosted CI was not run, say NOT RUN. Do not claim repository acceptance.

## 6. Boundaries

This assignment is read-only with respect to the canonical EIS branch. You may work in a separate fork/branch or provide a patch. No GitHub write permission is required for the review itself.

Do not:
- alter or merge canonical EIS branches;
- run paid simulation or use cloud credits;
- use proprietary PDK/foundry data;
- infer physical performance from ideal mathematics;
- claim model-quality or training results from Lean;
- issue an EIS/Conductor verdict.

## 7. First response requested

Before implementation, return:
1. a one-page reading/interpretation report;
2. a list of formalizable claims;
3. a list of blockers requiring EIS decisions;
4. a proposed minimal Lean module layout;
5. confirmation of Lean version and available execution environment.

Only after EIS reviews that response should the implementation scope be expanded.
