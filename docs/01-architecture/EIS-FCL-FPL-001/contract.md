# EIS-FCL-FPL-001 — Optical Interference Assurance Contract

**Document status:** Frozen specification baseline (`specified`)  
**Contract version:** 1.0.0  
**Freeze approval:** Human EIS owner authorized the Stage 1 specification freeze on 2026-12-03  
**Workstream:** Bidirectional Formal Assurance and Constraint Lowering  
**Owner:** Earth ICT, SPC  
**Repository boundary:** EIS Conductor architecture and engineering contract  
**Mathematical source candidate:** PhyslibAlpha optics interference contribution, PR #2

## 1. Purpose

This contract defines the first bounded demonstration of the EIS bidirectional assurance method:

1. **Formal Constraint Lowering (FCL):** refine an engineering requirement into explicit mathematical, computational, and evidence obligations.
2. **Formal Proof Lifting (FPL):** formalize the relevant mathematical claims and establish them with kernel-checked Lean proofs.
3. **Implementation testing:** compare an independent numerical implementation with the mathematical reference.
4. **Evidence recording:** preserve provenance and distinguish proof, computation, simulation, and physical measurement.

This is an abstract complex-field identity demonstrator. It is not a detector model, MZI qualification, foundry qualification, or claim of measured photonic performance.

## 2. Normative mathematical contract

Let the input field amplitudes be finite complex numbers:

\[
a,b\in\mathbb C.
\]

Define the combined field:

\[
E(a,b)=a+b.
\]

Define the field-normalized intensity:

\[
Y(a,b)=|a+b|^2.
\]

Define the interference contribution:

\[
C(a,b)=2\operatorname{Re}(a\overline b).
\]

The required identity is:

\[
\boxed{Y(a,b)=|a|^2+|b|^2+C(a,b).}
\]

For the Lean representation, squared magnitudes are represented by \(\operatorname{Complex.normSq}\), with \(\operatorname{Complex.normSq}(z)=|z|^2\). The unscaled cross-term is:

\[
c(a,b)=\operatorname{Re}(a\overline b),\qquad C(a,b)=2c(a,b).
\]

The identity is therefore independent of detector responsivity, insertion loss, noise, calibration, wavelength-dependent transfer functions, or a particular optical device.

### 2.1 Conventions and scope

- The conjugation is on the second field in \(a\overline b\).
- The quantity \(Y\) is field-normalized squared magnitude, not electrical detector current or power in calibrated physical units.
- No time-harmonic convention such as \(e^{+i\omega t}\) or \(e^{-i\omega t}\) is required to establish this static algebraic identity. A later device-level contract must state its convention explicitly.
- The mathematical identity holds for all complex \(a,b\). The numerical reference implementation will additionally restrict inputs to finite IEEE-754 binary64 components within its declared test range.
- No claim is made that this identity alone specifies the output port, transfer matrix, or detector behavior of an MZI.

## 3. Engineering requirement

**REQ-INT-001 — Interference decomposition**

Given two valid complex field amplitudes \(a\) and \(b\), the reference computation shall return the combined field-normalized intensity and its decomposition into the two individual intensity contributions and the explicit interference contribution.

The direct and decomposed numerical calculations shall agree within the declared numerical tolerance over the declared test domain.

This requirement concerns the reference computation of the mathematical identity. It does not assert physical device conformance.

## 4. Constraint-lowering obligations

| Constraint ID | Lowered obligation | Verification route |
|---|---|---|
| FCL-INT-001 | Inputs are two complex field amplitudes in the declared finite numerical domain. | Input-domain checks |
| FCL-INT-002 | Combined field is defined as \(a+b\). | Reference implementation review and tests |
| FCL-INT-003 | Direct intensity is \(|a+b|^2\). | Independent direct calculation |
| FCL-INT-004 | Decomposed intensity is \(|a|^2+|b|^2+2\operatorname{Re}(a\overline b)\). | Lean identity and independent calculation |
| FCL-INT-005 | The conjugation and cross-term ordering are explicit. | Contract review and Lean definition mapping |
| FCL-INT-006 | Direct and decomposed calculations agree within absolute and relative tolerances. | Python regression |
| FCL-INT-007 | Test inputs, software/toolchain identity, tolerances, and results are recorded. | Evidence manifest review |
| FCL-INT-008 | No numerical test is represented as a mathematical proof or physical measurement. | Evidence classification review |

### 4.1 Numerical test policy

The initial reference target is IEEE-754 binary64 arithmetic, with provisional tolerances:

- absolute tolerance: \(10^{-12}\);
- relative tolerance: \(10^{-12}\).

These are engineering test thresholds, not mathematical assumptions. The implementation must record both values before executing the acceptance suite. A failed test must be investigated; tolerances must not be widened merely to obtain a pass.

The initial bounded test domain is:

\[
|\operatorname{Re}(a)|,|\operatorname{Im}(a)|,
|\operatorname{Re}(b)|,|\operatorname{Im}(b)|\le 10^6.
\]

Inputs and outputs must be checked for finiteness. Any future expansion of the domain or change of numeric type requires a versioned contract change.

## 5. Formal proof-lifting obligations

The candidate Physlib source provides these declarations in namespace `Optics`:

1. `Optics.opticalCrossTerm` — unscaled real cross-term definition.
2. `Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm` — interference decomposition identity.
3. `Optics.opticalCrossTerm_comm` — cross-term symmetry.
4. `Optics.abs_opticalCrossTerm_le_norm_mul_norm` — bound on the unscaled cross-term.

The principal FPL obligation is the Lean identity corresponding to REQ-INT-001. The symmetry and bound lemmas provide supporting mathematical properties; they do not replace the main identity.

**Source candidate:** [EarthICTSPC/physlib PR #2](https://github.com/EarthICTSPC/physlib/pull/2)  
**Source branch:** `ci/lean4-optics-verification`  
**Source commit:** `7e4745113db191c688200864dfb8a13695aca89a`  
**Source file blob:** `PhyslibAlpha/Optics/Interference.lean`, blob `4d322a2e1f6c25e10e9796db9712c83986d170dd`

PR #2 is open and unmerged. Its source is a candidate dependency, not an upstream-accepted Physlib result. The exact source revision and CI evidence must be refreshed before this contract is marked formally verified.

## 6. Independent computational test obligations

The Python reference shall implement two separately expressed calculations:

**Direct path**

\[
Y_{direct}=|a+b|^2.
\]

**Decomposed path**

\[
Y_{decomp}=|a|^2+|b|^2+2\operatorname{Re}(a\overline b).
\]

The regression suite shall include:

- both fields zero;
- one field zero;
- equal fields;
- opposite-phase fields;
- quadrature-phase fields;
- unequal magnitudes;
- deterministic randomized complex inputs;
- The pseudorandom generator, algorithm, seed, and sample count must be fixed before execution and recorded in the evidence manifest.
- values near the declared numerical-domain bounds.

For each test, record the inputs, both outputs, absolute error, relative error, and pass/fail result. Define absolute error as `abs(Y_direct - Y_decomp)`. A test passes when `absolute_error <= atol + rtol * abs(Y_direct)`. When `Y_direct = 0`, record relative error as null and apply the absolute-tolerance term; otherwise record `absolute_error / abs(Y_direct)`.

The test suite is independent computational evidence. It is not a proof that all real-valued or complex-valued inputs satisfy the identity, and it is not evidence of a fabricated device.

## 7. Evidence classification

Every result must use the appropriate EIS evidence class:

| Evidence class | What it establishes here |
|---|---|
| Specification | The requirement, definitions, domain, and acceptance rules are explicit. |
| Formal proof | The stated mathematical proposition is kernel-checked under its Lean assumptions. |
| Computational | The reference implementation passed specified finite test cases and tolerances. |
| Simulation | Not part of this first demonstrator. |
| Experimental / measured | Not part of this first demonstrator. |

A successful Lean build does not establish Python numerical agreement. Python agreement does not establish a physical optical implementation. Neither establishes detector calibration, MZI performance, energy efficiency, or foundry manufacturability.

## 8. Acceptance and disposition

This contract may advance through these states:

- `draft`: content is under development or review.
- `specified`: human-reviewed definitions, domain, constraints, and acceptance criteria are frozen. This is the frozen state of this version.
- `formally-verified`: the required Lean declarations build and their proof dependencies have been audited.
- `computationally-demonstrated`: the independent reference suite passes and its complete provenance is recorded.

The overall demonstrator may be marked complete only when all applicable obligations have evidence. Physical or experimental states are not applicable to this algebraic demonstrator.

Conductor dispositions:

- `PASS`: every applicable required obligation has acceptable evidence.
- `FAIL`: an obligation is demonstrably violated.
- `INSUFFICIENT_EVIDENCE`: evidence is missing or inconclusive.
- `EXPERIMENT_REQUIRED`: a specific follow-up experiment is needed.

No missing proof, test, or provenance field may be silently treated as a pass.

## 9. Explicit non-goals

This contract does not:

- prove the complete Tian Photonic Transformer Chip architecture;
- prove existence of a general singular-value decomposition;
- establish a complete real-to-complex matrix lift;
- specify a particular MZI transfer matrix or detector response;
- establish SOI device performance, foundry design rules, or process tolerances;
- qualify RU-001 or RU-002;
- demonstrate a 64×64 photonic transformer;
- establish TOPS/W, energy-per-useful-transformation, or commercial advantage.

These require separate contracts, assumptions, and evidence.

## 10. Change control

Changes to the mathematical definitions, numerical domain, tolerances, Lean source dependency, or acceptance rules require a versioned contract update.

This version was reviewed and frozen by authorization of the human EIS owner on 2026-12-03. Any change to its normative content requires a versioned contract update. The Physlib mathematical source remains independently governed by Physlib's contribution and review policies.

---

**Governing sequence:** Lower the requirement. Prove the mathematics. Test the implementation. Record the evidence.
