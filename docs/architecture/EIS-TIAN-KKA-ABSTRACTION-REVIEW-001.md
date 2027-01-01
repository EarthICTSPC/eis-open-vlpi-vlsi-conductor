# EIS-TIAN-KKA-ABSTRACTION-REVIEW-001

**Status:** DRAFT — ABSTRACTION DESIGN / INDEPENDENT REVIEW REQUIRED  
**Parent:** EIS-TIAN-SOURCE-TO-LEAN-TRACEABILITY-001 (PR #197)  
**Decision:** No existing Lean semantics changed; no source ambiguity resolved by this document.

## 1. Purpose

Define a minimal, layered mathematical vocabulary for representing the published Tian KKA descriptions while keeping source claims, EIS conventions, and unresolved implementation details separate.

The abstraction is intended to support teaching, source-faithful formalization, and later physical modelling. It is not a claim that EIS has reproduced the complete PTC/KKA implementation.

## 2. Governing rules

1. Formalize explicit source statements faithfully.
2. Parameterize or mark UNKNOWN what the source does not define.
3. Keep competing source descriptions as separate typed candidates.
4. Do not infer physical implementation from a mathematical expression alone.
5. Do not alter existing theorem statements or meanings as part of this review.
6. Every definition must state its domain, codomain, units where applicable, assumptions, source class, and provenance.

## 3. Proposed abstraction layers

### L0 — Complex optical fields

Represent a field as a complex amplitude, with phase and magnitude available as derived views:

- field domain: complex numbers (or a separately justified richer state);
- magnitude and phase are properties of the field;
- field superposition is distinct from detected intensity;
- optical power/intensity requires an explicit normalization and physical interpretation.

The identity
`|A+B|^2 = |A|^2 + |B|^2 + 2 Re(A conj(B))`
is an algebraic field identity. It does not alone specify a detector, coupler, port, or measured current.

### L1 — Interference and readout operators

Keep at least these quantities distinct:

- **Total two-field intensity:** the norm-square expression above.
- **Tian printed operator:** `tianOperator(A,B) = Re(A * conj(B))`, following the coefficient-one expression printed in main-text Eq. (1).
- **EIS cross term:** `crossTerm(A,B) = 2 * Re(A * conj(B))`, the existing coefficient-two mathematical quantity.
- **Detector output:** a separate model with explicit responsivity, gain, port convention, reference phase, arm factors, and balanced-detection assumptions.

Where the current EIS development uses a different established name or convention, reviewers must map it before implementation. The proposed relation `crossTerm = 2 * tianOperator` is an algebraic normalization relation, not a claim that either quantity alone is the complete physical detector output.

### L2 — Encoding and modulation

Represent encoding as a typed map from a control/input domain to a complex optical field or state. Keep separate:

1. pure-phase encoding;
2. amplitude–phase-coupled encoding;
3. ideal independent amplitude/phase control;
4. physical drive-to-field response, including calibration and operating conditions.

Do not identify an EIS candidate encoding with Tian's physical encoding without a source locator and a justified mapping. Heater coefficients, phase offsets, reachable ranges, thermal coupling, and device variation remain symbolic or UNKNOWN absent evidence.

### L3 — Score and weight semantics

Do not give `α` a guessed meaning.

Separate candidate types for:
- raw score values;
- transformed/encoded score state;
- weighting coefficients or matrices;
- any detector/readout result;
- value operands.

The SI-13 step `Z = α × V` does not, by itself, establish whether α is a digital scalar, matrix, normalized weight, optical amplitude, detector value, or another encoded quantity. Shapes, contraction axes, normalization, and conversion boundaries are unresolved.

### L4 — Attention composition candidates

Preserve two distinct specifications:

**Candidate A — main-text Eq. (2):**
`(Q_kkaᵀ □ K_kka) □ V_kka`

**Candidate B — SI-13 Algorithm 3:**
`S = Q_kka □ K_kkaᵀ`, followed by `Z = α × V`.

Candidate B retains α as an explicit unresolved input. Do not assume α = SoftMax, do not infer an optical encoding, and do not infer Candidate A and Candidate B are equivalent. Do not label the difference a typo without author/source evidence.

Ordinary multiplication in conventional attention, RFF derivations, and linear MZI/BPD product embodiments must remain separately typed and sourced.

## 4. Minimal Lean design questions

Reviewers should propose types and signatures (Lean pseudocode is acceptable) for:

- `OpticalField` and field superposition;
- `TotalIntensity`;
- `TianOperator`;
- `EISCrossTerm`;
- parameterized `DetectorModel` / `BalancedReadout`;
- `Encoding` and `DriveResponse`;
- `Score`, `EncodedScore`, and `Weight`;
- `MainTextKKA` and `SI13KKA` as distinct candidate constructions.

Prefer small composable definitions over a monolithic KKA function. Avoid dependent complexity unless it materially prevents shape or unit errors. Make tensor dimensions and index orientation explicit at the composition boundary.

## 5. Required elementary properties and adversarial checks

At minimum, examine:

1. Conjugation and real-part identities for the Tian operator.
2. The exact factor-of-two relation between the two named cross-term conventions.
3. Counterexamples showing total intensity is not generally equal to the cross term.
4. Cases where a scalar-weighted value operation cannot be identified with an interference operation absent additional encoding assumptions.
5. Shape/orientation checks for Qᵀ□K and score-to-value composition.
6. Whether a proposed score type accidentally permits an unsupported SoftMax interpretation.
7. Whether detector gain/responsivity and optical-field scaling are dimensionally consistent.

No theorem should assert physical reachability, detector calibration, or attention equivalence merely from algebraic field identities.

## 6. Evidence and provenance

Each abstraction item must carry:
- source locator(s), or explicit EIS-origin label;
- status: SOURCE_REPORTED / ASSUMED / DERIVED / UNKNOWN / MEASURED;
- mathematical domain and codomain;
- units or dimensionless status;
- assumptions and parameter dependencies;
- Lean module/declaration mapping when implemented;
- independent review disposition.

The author clarification request to Tian/Xiang is pending. A reply may refine the interpretation but is not required to develop these neutral interfaces. Record any later reply verbatim or as a preserved correspondence artifact, with date and provenance, before using it to resolve a source ambiguity.

## 7. Non-goals

This review does not:
- choose between the two published KKA candidate paths;
- define α;
- claim full SoftMax equivalence;
- validate a physical chip, PDK, heater, detector, or fabrication process;
- establish performance, energy, area, or accuracy claims;
- modify existing Lean theorem semantics;
- issue a Conductor ACCEPT verdict.

## 8. Deliverables

1. Abstraction diagram and typed interface proposal.
2. Source-to-abstraction mapping table.
3. Lean pseudocode for the minimal types and candidate pipelines.
4. At least three counterexamples/adversarial tests.
5. Unit, shape, normalization, and provenance audit.
6. Explicit list of UNKNOWNs and assumptions.
7. Reviewer statement separating personally verified facts from inference.

## 9. Acceptance

Accept the abstraction review only when independent reviewers agree that:
- the four layers (field, readout/operator, encoding, score/composition) are not conflated;
- both source candidate pipelines remain representable without an implicit equivalence;
- α remains unresolved unless source evidence resolves it;
- the factor-of-two convention is named and explicit;
- no physical claim is smuggled into an ideal mathematical definition;
- the proposal can be implemented without silently changing existing Lean semantics.

**Current state: DRAFT / REVIEW NOT DISPATCHED.** Parent source gate remains INCONCLUSIVE / NOT RUN.

## 10. Foundational Lean interface prototype

A deliberately small, self-contained Lean prototype is provided at `docs/lean-prototype/EIS/Tian/KKA/Foundations.lean`. It introduces `OpticalField`, `totalIntensity`, `tianOperator`, `eisCrossTerm`, a parameterized `DetectorParameters`/`detectorReadout` boundary, `Encoding`, distinct `Score` and `EncodedScore` wrappers, a generic `ScoreValueOperation`, and explicit candidate/status tags.

**Verification status: NOT BUILD-VERIFIED.** The current execution environment did not provide a Lean/Lake compiler, and the repository is not the canonical PhysTianLib Lean project. Treat this file as a reviewable interface prototype only. Before integration, confirm the target module and imports, compile it under the pinned Lean 4.36.0 toolchain, and add a reproducible CI build. No claim of compilation or theorem validation is made.
