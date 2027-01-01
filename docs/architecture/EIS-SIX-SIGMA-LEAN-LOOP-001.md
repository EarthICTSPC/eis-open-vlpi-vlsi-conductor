# EIS-SIX-SIGMA-LEAN-LOOP-001 — Closed Engineering Evidence Loop

**Status:** DRAFT / RESEARCH ONLY / NOT APPROVED FOR PRODUCTION  
**Owner:** Earth ICT, SPC (EIS)  
**Purpose:** Establish a closed, auditable path from Tian's published mathematics to formal proof, engineering embodiment, qualified measurement, and model correction.

## 1. Governing principle

**Lean must faithfully support the mathematics in Tian's published works. It must not replace that mathematics with a more convenient EIS model and then mistake the resulting proof for a proof of Tian's work.**

Tian's papers and patents are primary documentary sources. Tian's fabricated chip and reported experiments are physical evidence. A conflict between a Lean model and physical evidence is a reason to inspect the model, its transcription, assumptions, scope, and interpretation. A Lean theorem does not refute a physical result.

The repository remains the source of truth. Agent statements and local build claims are not accepted evidence until reproduced against immutable source and recorded by the EIS evidence process.

## 2. Closed loop

1. **Intent and source capture** — identify the engineering question and freeze the exact paper, patent, figure, equation, supplement, source URL/DOI, page/section, and source digest.
2. **Architecture-neutral workload** — state inputs, outputs, domains, precision, workload and acceptance predicates without presupposing a chip topology.
3. **Formal lifting** — transcribe the published mathematics faithfully; distinguish source-reported statements, EIS interpretation, assumptions, and derived lemmas.
4. **Canonical representation** — freeze operator names, types, dimensions, conventions, units, domains, and versioned encoding/readout laws. Preserve distinct operators where the source distinguishes them.
5. **Formal verification** — compile with pinned Lean and dependencies; verify theorem statements against source anchors; audit compiled axioms and `sorryAx`; preserve hashes and logs.
6. **Authorised lowering** — map the canonical operation into resources, schedule, netlist, PDK, layout, and simulation/fabrication package under explicit permissions.
7. **Physical realisation** — record exact device, process, layout, package, calibration and operating conditions.
8. **Qualified measurement** — qualify the measurement system, calibration, traceability, uncertainty, repeatability and reproducibility before interpreting device data.
9. **Performance and capability** — evaluate frozen CTQs, distributions, yield/capability and confidence intervals against a declared workload and system boundary.
10. **Root cause and learning** — investigate deviations, update physical models and constraints, preserve the prior evidence, and re-run affected formal and engineering gates.

The loop closes only when the learning updates the canonical models, constraints, or source interpretation and the changed artifacts are re-verified.

## 3. Lean gate — formal mathematics only

Every required obligation must have:
- a stable obligation ID;
- a precise statement and source anchor;
- a stable Lean declaration name;
- declared premises and dependencies;
- epistemic status: `SOURCE_REPORTED`, `ASSUMED`, `DERIVED`, `UNKNOWN`, or `MEASURED`;
- proof status: `PROVED_KERNEL`, `AXIOMATIZED_ASSUMED`, `SORRY_OR_OPEN`, or `BLOCKED`;
- exact source commit, Lean version, dependency manifest digest, command, exit status, and evidence digests.

The machine gate must:
- build the exact submitted source under the pinned toolchain;
- compare registered theorem statements with the compiled declarations;
- audit transitive axioms from the compiled environment;
- reject `sorryAx`, unapproved axioms, `unsafe`/other prohibited constructs, statement mismatches, and digest mismatches;
- emit an immutable trace and complete logs;
- let Conductor independently derive `ACCEPT`, `REJECT`, or `INCONCLUSIVE`.

A successful build is not by itself an accepted proof. A proof of an ideal mathematical model does not establish that a fabricated device satisfies the model's assumptions.

## 4. Six Sigma measurement gate — separate from Lean

Six Sigma capability is not a Lean proof count or CI badge. Before a physical capability claim, EIS must freeze:
- critical-to-quality characteristics (CTQs), workload, operating envelope and acceptance limits;
- measurement method, calibration, reference standards and traceability;
- measurement-system analysis, including bias, linearity, stability, repeatability and reproducibility as applicable;
- sampling plan, population, lot/device identity and exclusions;
- uncertainty budget and raw-data custody;
- capability method (for example Cp/Cpk or Pp/Ppk), distribution assumptions, confidence interval and decision rule;
- root-cause and corrective-action records.

Do not claim a sigma level or process capability from a small prototype sample, model simulation, ideal Lean theorem, or unqualified measurement system.

## 5. First executable reproduction gate — EIS-REPRO-001

The first executable formal gate is independent reproduction of:
- **Build A:** PhysTianLib and TianKKA, Lean 4.36.0, no Mathlib;
- **Build B:** repaired EISKKA, Lean 4.35.0 with pinned Mathlib and Physlib.

The reproduction package supplies exact source commits/bundles, setup checks, build scripts, theorem/axiom audits, Lean kernel replay, and (for Build A) nanoda replay. The workflow must verify the outer archive SHA-256 and the package's internal SHA256SUMS before running setup or Lean.

Expected declaration/theorem counts are diagnostic comparison targets from the author-run package, not pass criteria to be blindly asserted. A difference is a finding; the workflow must preserve actual logs and counts.

The package's own clean-room rehearsal is author-run evidence, not independent EIS reproduction. Hosted CI and independent review remain separate evidence.

## 6. First gate acceptance

EIS-REPRO-001 may be classified:
- `PASS`: archive and all source identities verified; both builds complete; declared axiom audits pass; required Lean-kernel and second-kernel replay checks pass; logs and manifests are preserved.
- `FAIL`: an actual source/build/proof/audit check fails, or an identity/policy check is violated.
- `BLOCKED`: required source archive, toolchain, dependency service or runner capability is unavailable.
- `NOT_RUN`: no execution has occurred.

Never convert a missing executable, network outage, missing artifact or skipped audit into a theorem failure or an audit pass.

## 7. Boundaries

- No theorem is added merely to force agreement with an EIS hypothesis.
- No published Tian operator is silently renamed or replaced.
- Ideal, simulated, source-reported and measured claims remain distinct.
- No LLM can override the Lean kernel or Conductor.
- No topology, PDK, paid simulation, foundry access, fabrication, or deployment is authorised by this document.
- No physical or energy claim is implied by a Lean CI result.

**EIS principle:** Theory once. Engineering many times. Evidence every time.
