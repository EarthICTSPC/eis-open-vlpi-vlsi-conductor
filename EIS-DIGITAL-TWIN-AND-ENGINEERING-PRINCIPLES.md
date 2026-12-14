# EIS Digital Twin and Engineering Principles

Status: architectural principle, adopted for EIS repository workflows
Date: 2026-12-14

## 1. Source of truth

**The repository is the source of truth. The LLM is a replaceable engineering assistant.**

EIS engineering state must be reconstructible from version-controlled artifacts,
not from a model's context window, memory, private conversation history, or
unsupported recollection.

The authoritative record consists of:
- requirements, contracts, assumptions, and decision records;
- source code, formal proofs, constraints, and generated artifacts;
- pinned toolchains, build scripts, and CI workflows;
- commits, pull requests, Actions runs, logs, and test artifacts;
- experiment manifests, raw results, provenance, and qualification decisions.

An LLM may propose, explain, review, or implement changes. It is not the
authority for whether a change exists, compiles, passes, or qualifies.

## 2. Evidence discipline

Every material engineering claim must be traceable to an artifact and an
evidence class. Distinguish at minimum:
- SOURCE_REPORTED
- ASSUMED
- DERIVED
- FORMALLY_PROVED
- SIMULATED
- MEASURED
- QUALIFIED

A successful CI run establishes only the checks that workflow actually ran.
A Lean theorem establishes only its stated conclusion under its stated
hypotheses. Simulation is not measurement; measurement is not automatically
qualification.

Failures are retained as engineering evidence. Repairs are reviewable,
scoped, and tied to exact source commits. Do not silently overwrite failed
experiments or weaken theorem statements to obtain green CI.

## 3. Replaceable assistants; reproducible work

A new engineer or a different LLM, with no access to earlier conversations,
must be able to:
1. identify the active branch and source commit;
2. read the current contract and its assumptions;
3. reproduce the prescribed build and tests;
4. inspect the actual CI result and logs;
5. distinguish passed gates from open obligations.

When a workflow depends on undocumented conversational context, it is not yet
a reproducible EIS workflow. Move the durable decision or requirement into the
repository.

## 4. Mathematical abstractions are not physical architecture

A Lean structure is a modeling choice, not proof that the physical system has
that organization.

In particular, `BlockPartition` in the current VLPI contract is a
mathematical grouping of token indices by a bounded natural-number label.
It does not, by itself, establish:
- contiguous token ranges;
- a maximum physical block occupancy;
- a spatial, temporal, or spatiotemporal video tiling;
- an optical routing, fan-out, or locality architecture;
- a realizable SOI photonic layout or its loss, crosstalk, or thermal behavior.

The existing block-based tiling theorem must therefore be described as a
**conditional result for an abstract block-grouping model**. It must not be
presented as a physical requirement of EIS or as the uniquely correct
organization for video inference.

Alternative video-inference organizations must be evaluated from the
photonic computation and workload outward. Candidate structures may include
spatial neighborhoods, temporal windows, multiscale or patch hierarchies,
content-dependent sparse coupling, optical broadcast/fan-out, and hybrid
spatiotemporal coupling. These are hypotheses to model and test, not
preselected architecture.

The next model should identify:
- the token/feature indexing and its mapping to video space and time;
- which interactions are local, global, sparse, or shared;
- how the optical network realizes those interactions;
- the physical cost terms (insertion loss, fan-out, detector/noise budget,
  reconfiguration, thermal control, and E/O conversion);
- the quality/error bound for the actual inference task.

Only then should Lean formalize the chosen abstraction. Keep a generic
coupling formulation where possible, and make any block, window, or locality
assumption explicit and independently justified.

## 5. CI acceptance and qualification

The governing sequence is:

1. reproducible toolchain and dependencies;
2. reusable foundation build;
3. unchanged baseline contract compile/test;
4. isolated repair branch and unchanged theorem statements;
5. mathematical and dimensional review;
6. numerical known-answer tests;
7. simulation/calibration with evidence and accounting gates;
8. physical qualification from appropriate physical evidence.

**The CI runner decides whether the submitted source passes the configured
checks. The evidence record decides what those checks mean.**

## 6. Operational rule

Tidy3D explores. The Conductor remembers and governs. Physical evidence
determines qualification.

GitHub is the durable EIS digital twin; assistants are replaceable clients of
that record.
