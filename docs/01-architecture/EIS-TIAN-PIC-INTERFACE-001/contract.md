# EIS-TIAN-PIC-INTERFACE-001 — Single-Channel Interference Contract

**Version:** 1.0.0  
**Status:** FROZEN — human-approved v1.0.0 baseline  
**Owner:** Earth ICT, SPC  
**Reference:** Tian et al., “Photonic transformer chip: interference is all you need,” PhotoniX 6, 45 (2025), DOI: 10.1186/s43074-025-00182-7  
**Mathematical source candidate:** EarthICTSPC/physlib, PR #2, Optics.Interference

## 1. Purpose

This is the smallest PIC-level interface test for the EIS Formal Constraint Lowering (FCL) and Formal Proof Lifting (FPL) loop. It takes Tian's published two-field interference operation and gives it a precise logical port contract. The virtual netlist is derived from this contract.

Conductor is the orchestration and decision system. Acceptance gates are its authority: no transition is accepted merely because a file exists, a proof compiles, a numerical test passes, or a solver converges. Each gate requires the evidence class and provenance specified here.

This is a logical reference model. It is not a claim that the fabricated Tian MMI has an ideal 50:50 transfer matrix, zero loss, perfect balance, or the exact port phases used in the canonical mathematical realization.

## 2. Source verification and convention

**Primary-source verification:** the version-of-record article was checked at the publisher page, DOI 10.1186/s43074-025-00182-7. Equation 1 is printed as `a □ b = |a|² + |b|² + 2 Re(ab*)`, and the accompanying text says balanced photon detection removes the intensity-superposition term, leaving the real cross-term. This supports the real-quadrature provenance and the factor of 2 used by the balanced-difference identity. It does not specify the ideal logical 2×2 matrix or the physical MMI's complete complex S-matrix. Source: Tian et al., *PhotoniX* 6, 45 (2025), Eq. 1, https://doi.org/10.1186/s43074-025-00182-7.

Tian et al. state the interference operation as

\[
a \square b = |a|^2 + |b|^2 + 2\operatorname{Re}(ab^*)
\]

and explain that balanced photon detection removes the intensity-superposition terms, leaving the real cross-term as the interference contribution (Eq. 1; “Principle and hardware architecture”). The article describes the prototype as splitting light into A and B arms, producing separate time-varying fields A_i(t), broadcasting B(t) to the channels, and integrating Re(A_i(t)B_i*(t)). Figure 2 identifies signal (S) and monitor (M) outputs and says the passive prototype uses two power meters at the two grating-coupler outputs for BPD.

**Contract convention:** use Re(A conjugate(B)), with conjugation on B. No interchange with Im(A conjugate(B)) is permitted.

The paper establishes the real cross-term at the functional level. The inspected main-text description does not fully specify a canonical complex 2×2 scattering matrix, its port ordering, or the absolute phase of every physical MMI port. Therefore the matrix below is an explicitly chosen logical reference realization, not a recovered or asserted physical Tian MMI S-matrix.

## 3. Logical interface

### 3.1 Inputs

| Port | Type | Meaning |
|---|---|---|
| A_IN | complex field amplitude | Channel-specific field A |
| B_IN | complex field amplitude | Shared/reference field B presented to this channel |

Mathematical domain: A,B ∈ ℂ. Initial computational domain: finite IEEE-754 binary64 real and imaginary components, each with magnitude at most 10^6.

### 3.2 Canonical logical two-output realization

For an ideal balanced, lossless reference coupler, define

\[
\begin{bmatrix}S\\M\end{bmatrix}
=
U_{ref}\begin{bmatrix}A\\B\end{bmatrix},
\qquad
U_{ref}=\frac{1}{\sqrt 2}
\begin{bmatrix}1&1\\1&-1\end{bmatrix}.
\]

Thus

\[
S=\frac{A+B}{\sqrt2},\qquad M=\frac{A-B}{\sqrt2}.
\]

The ideal output intensities are

\[
P_S=|S|^2=\frac12|A+B|^2,\qquad
P_M=|M|^2=\frac12|A-B|^2.
\]

With output order S then M and differential sign S minus M,

\[
\Delta P=P_S-P_M=2\operatorname{Re}(A\overline B),
\]

and

\[
P_S+P_M=|A|^2+|B|^2.
\]

The reference matrix is unitary. It is a canonical mathematical realization of the real cross-term, not a claim about the detailed physical phase convention or transfer matrix of Tian's fabricated MMI. A later physical-device contract must use measured or source-confirmed complex S-parameters and explicit port mapping.

### 3.3 Sign and phase conventions

- Input vector order: [A,B]^T.
- Output vector order: [S,M]^T.
- Differential sign: P_S − P_M.
- Complex conjugation: A times conjugate(B).
- Cross-term: 2 Re(A conjugate(B)).
- No time-harmonic convention is needed for this static algebraic test.
- Any future Im convention must identify the phase-reference rotation or coupler transform that produces it and prove the conversion.

## 4. Required identities

**REQ-TPI-001 — Balanced difference**

\[
P_S-P_M=2\operatorname{Re}(A\overline B).
\]

**REQ-TPI-002 — Ideal-reference power conservation**

\[
P_S+P_M=|A|^2+|B|^2.
\]

**REQ-TPI-003 — Unitary reference transform**

\[
U_{ref}^*U_{ref}=I,\qquad U_{ref}U_{ref}^*=I.
\]

**REQ-TPI-004 — Tian convention preservation**

The reported logical interference quantity is the real cross-term in Tian Eq. 1. Any alternative quadrature convention must be represented by an explicit transform with a separately checked identity.

## 5. Known-answer vectors

For A=1 and B=exp(iφ):

| φ | P_S | P_M | ΔP |
|---|---:|---:|---:|
| 0 | 2 | 0 | +2 |
| π/2 | 1 | 1 | 0 |
| π | 0 | 2 | −2 |

These are normalized mathematical outputs, not physical optical power units.

## 6. Formal proof-lifting map

The candidate Physlib file PhyslibAlpha/Optics/Interference.lean defines Optics.opticalCrossTerm(a,b) as the real part of a times the conjugate of b, and proves Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm. This is the appropriate existing algebraic lemma for the real-cross-term decomposition. It does not alone prove the selected two-output transform or unitarity of U_ref; those are additional proof obligations.

Source candidate: [Physlib PR #2](https://github.com/EarthICTSPC/physlib/pull/2), branch ci/lean4-optics-verification. PR #2 is open and unmerged; no upstream acceptance is claimed.

## 7. Constraint-lowering obligations

| ID | Requirement | Verification |
|---|---|---|
| TPI-C-001 | Exactly two complex input field ports A_IN and B_IN. | Netlist schema validation |
| TPI-C-002 | Explicit canonical 2×2 unitary reference matrix. | Lean proof and matrix regression |
| TPI-C-003 | Output order is S then M. | Netlist and test assertions |
| TPI-C-004 | Differential is S minus M. | Lean theorem and known-answer tests |
| TPI-C-005 | Cross-term is 2 Re(A conjugate(B)). | Physlib mapping and Lean proof |
| TPI-C-006 | Output sum equals input power. | Lean theorem and numerical test |
| TPI-C-007 | Inputs are finite; binary64 component magnitudes ≤ 10^6. | Python validator |
| TPI-C-008 | Direct and decomposed paths agree at atol=rtol=10^-12. | Python tests |
| TPI-C-009 | Evidence records contract version, source revisions, vectors, runtime, and tolerances. | Evidence-manifest review |
| TPI-C-010 | Ideal reference is not represented as physical MMI characterization. | Conductor acceptance review |

Numerical comparison rule: |actual − expected| ≤ 10^-12 + 10^-12|expected|. These are provisional numerical thresholds, not mathematical assumptions. Do not widen tolerances merely to obtain a pass.

## 8. Acceptance gates

1. **G0 — Source/convention:** Tian Eq. 1 and the Physlib real-cross-term definition are pinned and reviewed. Re/Im, conjugation, input/output order, and differential sign are explicit.
2. **G1 — Contract:** human owner reviews and freezes this contract version.
3. **G2 — Netlist:** virtual netlist parses; component and port references resolve; topology traces to this contract.
4. **G3 — Formal:** Lean proves REQ-TPI-001 through REQ-TPI-003; dependencies and axioms are recorded.
5. **G4 — Computational:** independent Python implementation passes known-answer, edge, and randomized tests within frozen tolerances.
6. **G5 — Simulation:** only after G0–G4, an explicitly authorized EM simulation may characterize a candidate geometry. Solver completion alone is not acceptance.
7. **G6 — Physical:** measured complex transfer data, port mapping, loss, imbalance, and detector calibration are compared against a separately frozen physical-device contract.

A failed gate yields FAIL; missing or inconclusive evidence yields INSUFFICIENT_EVIDENCE; a required targeted experiment yields EXPERIMENT_REQUIRED. Later gates cannot override a failed or missing prerequisite.

## 9. Evidence boundaries

| Evidence | Establishes | Does not establish |
|---|---|---|
| Tian publication | Published functional convention and described prototype architecture | Exact physical MMI complex S-matrix for this virtual block |
| Physlib Lean proof | General algebraic identity under Lean definitions | Floating-point behavior or hardware |
| Interface Lean proof | Properties of the canonical logical matrix | Fabricated-device behavior |
| Python regression | Finite test behavior in declared numeric domain | Universal truth or physical performance |
| Tidy3D/FDTD | Simulated behavior of a specified geometry/material model | Fabrication conformance or measured behavior |
| Physical measurement | Observed behavior of a specimen under recorded conditions | General process yield or other devices |

## 10. Explicit non-goals

This contract does not model MZI field generators, heater transfer functions, amplitude-phase coupling, 1×N splitter, shared-B broadcast tree, 10-channel array, 33 phase-shifter controls, time integration, detector responsivity/noise, grating couplers, foundry rules, or fabrication tolerances. Those require later contracts. It does not claim independent reproduction of Tian's PIC or KKA results.

## 11. Change control

Any change to field convention, matrix, port order, differential sign, numeric domain, tolerance, or acceptance gates requires a versioned contract update and regenerated netlist. Human EIS review is required before freeze.

**Governing sequence:** Lower the requirement. Prove the mathematics. Test the implementation. Record the evidence.


## 12. Freeze record

**Disposition:** FROZEN as v1.0.0 following explicit human approval.

- **Human approver:** Art Scott (human author / EIS owner)
- **Approval:** explicit approval in the ChatGPT conversation on 2026-12-04
- **Approved review revision:** `9dfcc0d85cdcfda62ed95306a733632601ecb146`
- **Frozen contract version:** `1.0.0`
- **Freeze-record commit:** recorded by the Git commit that updates this document and its companion YAML artifacts.
- **Scope:** the four interface decisions and REQ-TPI-001 through REQ-TPI-004 as stated in this contract.
- **No physical qualification:** the logical reference matrix remains an EIS mathematical fixture, not a recovered physical Tian MMI S-matrix.

The approval freezes the contract baseline (G1). It does not waive G2 repository CI revalidation, nor does it claim that G3 formal proof or G4 computational testing has been performed.

### 12.1 Convention provenance

The real cross-term convention is source-backed by Tian et al., Eq. 1: the article writes the interference term as (2\operatorname{Re}(ab^*)), with balanced photon detection removing the intensity-superposition terms. For this interface, (a=A) and (b=B), so the adopted form is (2\operatorname{Re}(A\overline B)). This is a functional convention citation, not evidence for a particular fabricated MMI scattering matrix.

### 12.2 Netlist polarity cross-check

Reviewed netlist baseline: `03c133f713d078ad488bd345a61af38536d38ea2`.

The reviewed connections are:
- `X1.S_OUT → S_OUT` and `X1.S_OUT → D_S.S_OUT`;
- `X1.M_OUT → M_OUT` and `X1.M_OUT → D_M.M_OUT`;
- `D_S.P_S → BPD1.P_S` and `D_M.P_M → BPD1.P_M`;
- `BPD1` computes `P_S - P_M`.

Therefore S is the positive input and M the negative input of the logical differential, matching the contract's (P_S-P_M) sign. This is a logical netlist cross-check only; it does not establish physical detector wiring or fabricated-device polarity.

### 12.3 Known gaps and required milestones

- **Schema gap:** no separate formal JSON Schema exists yet; current YAML was parsed and checked directly. Record resolution milestone as **v0.5.0**. Until then, validation must retain the explicit local structural checks and must not be described as JSON-Schema validation.
- **CI gap:** the current structural validation is local-only. Record status as `local_pass_pending_ci`; local PyYAML parsing and explicit graph endpoint checks have now been rerun on the review revision and passed; repository CI must independently rerun YAML parsing, endpoint/edge resolution, and requirement traceability **before G3 formal work begins**.
- **Reviewed baseline:** the pre-revision netlist and validation record are anchored to commit `03c133f713d078ad488bd345a61af38536d38ea2`. The review-control revision was commit `c0c7bca2be92963ff9de3e7f76d17161acdaf774`; the human-approved review head was `9dfcc0d85cdcfda62ed95306a733632601ecb146`.

### 12.4 Post-freeze gates

The following controls remain in force after freeze:
1. retains the four approved interface decisions and the four requirement IDs;
2. records the source citation, netlist polarity mapping, schema milestone, and CI prerequisite above;
3. preserves the logical-reference-only and no-physical-qualification boundaries;
4. has local YAML/graph revalidation recorded for the revision commit; and
5. leaves repository CI revalidation as a mandatory prerequisite before G3.

Human freeze approval has now been granted. G3 Lean work and G4 Python interface tests may begin as separate workstreams, but G3 is blocked until repository CI independently revalidates the YAML and graph checks. No simulation is authorized by this freeze.
