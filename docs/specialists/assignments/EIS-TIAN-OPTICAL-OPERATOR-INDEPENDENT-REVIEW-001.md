# EIS-TIAN-OPTICAL-OPERATOR-INDEPENDENT-REVIEW-001

**Status:** READY FOR INDEPENDENT REVIEW — NOT DISPATCHED  
**Parent gate:** EIS-TIAN-SOURCE-TO-LEAN-TRACEABILITY-001  
**Priority:** P0 — before Lean semantic changes  
**Authority:** Reviewer supplies findings only. EIS retains acceptance authority.

## Assignment

Independently examine the source semantics and mathematical formalization boundary between:

1. Tian's optical interference operation, main-paper Eq. (1);
2. the balanced-photon-detection (BPD) reduction described immediately after Eq. (1);
3. the conventional linear multiplication / matrix-product path described in supplementary SI-1;
4. the KKA forward-pass second-step discrepancy between main-paper Eq. (2) and SI-13 Algorithm 3, steps 13–14; and
5. the amplitude–phase-coupled KKA example in main-paper Eq. (3).

Do not assume the source conflict is resolved. Main-paper Eq. (2) uses □ at both stages; SI-13 Algorithm 3 uses □ for scores and α × V for the weighted sum. Determine what α means and whether this is an alternative path, an inconsistency, or a transcription / notation problem. Preserve both candidates until the source evidence supports a resolution.

## Frozen source references

- Main paper: Tian et al., *PhotoniX* 6, 45 (2025), DOI 10.1186/s43074-025-00182-7.
  https://link.springer.com/article/10.1186/s43074-025-00182-7
- Supplementary Information:
  https://static-content.springer.com/esm/art:10.1186/s43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf
- EIS source examination:
  docs/research/EIS-TIAN-SOURCE-TRACEABILITY-INITIAL-REVIEW-001.md
- EIS parent gate:
  docs/architecture/EIS-TIAN-SOURCE-TO-LEAN-TRACEABILITY-001.md

## Exact source locations to examine

### Main paper

- Eq. (1): optical interference expression and cross-term approximation; lines 72–77 in publisher HTML.
- Eq. (2): KKA attention approximation and Q/K/V constructions; lines 88–95.
- Eq. (3): pure-phase A1 and amplitude–phase-coupled B1; phase relation and initial offsets; lines 106–114.
- Lines 115–116: sequential Q/K/V projection and KKA pipeline.
- Lines 117–138: two-head ViT/MNIST evaluation and PTC implementation boundary.

### Supplement

- SI-1, S1–S4: conventional attention; MZI operand field definitions; BPD output; linear product and digital accumulation.
- SI-13, Algorithm 3, steps 11–14 (PDF page 28 / page-image index 27): KKA forward algorithm, □ score step and α × V weighted-sum step.
- SI-2, S5–S10: RFF argument and distributional assumptions for KKA's SoftMax approximation.
- SI-3, S11–S12: heater fitting and voltage-to-phase relationship.
- SI-4, S13 and Table S1: non-ideal calibrated interference model.
- SI-5, S14–S15: proposed RoPE optical extension.

## Required questions

1. Give the exact mathematical type and semantics of the paper's □ operation. Is Eq. (1) the total two-field intensity, a particular output-port intensity, or an abstract interference operator?
2. Starting from the actual 2×2 coupler / MZI scattering model and port convention, derive the detector outputs and their balanced difference. State every normalization and sign assumption.
3. Explain exactly which terms BPD cancels and under which detector / coupler assumptions. Is EIS's 2 Re(a conj(b)) definition equal to the paper's □, or only to a normalized readout-derived cross-term?
4. Formalize the Eq. (3) example. Identify the pure-phase operand, coupled operand, amplitude function, phase function, internal phase-shifter relation, and fabrication-induced initial phase offsets.
5. Reconcile main-paper Eq. (2)'s second □ with SI-13 Algorithm 3 step 14's α × V. What is α, and is the SI algorithm describing a distinct weighted-sum path?
6. Distinguish SI-1 linear product mode from KKA amplitude–phase-coupled mode. State the precise operating assumptions that make the former behave as conventional multiplication.
7. Determine what SI-2 proves, what it assumes statistically, and what remains an approximation. Do not claim arbitrary normalized SoftMax equivalence unless actually proved by the source.
8. Recommend the minimal Lean type boundary for (a) full interference intensity, (b) balanced detector output, (c) conventional real multiplication / dot product, (d) the main-text two-□ KKA path, and (e) the SI-13 □-then-× KKA candidate.
9. Identify counterexamples, missing assumptions, ambiguous notation, and any source inconsistencies.

## Required deliverables

- A source-to-claim table with exact equation / page / section locators.
- Derivations in a readable mathematical form.
- Proposed typed definitions and theorem statements (Lean pseudocode acceptable; no repository edits).
- A list of assumptions and unresolved ambiguities.
- At least three adversarial tests or counterexamples.
- Reviewer statement separating personally verified claims from material merely read or inferred.
- Reproducible calculations / scripts, if used, with tool and version information.

## Review rules

- No repository writes, PR approvals, Conductor verdicts, or theorem semantic changes.
- Do not infer device physics beyond the source.
- Do not treat a Lean proof as validation of empirical premises.
- Do not treat the KKA paper's learning-capability approximation as an identity.
- Preserve the distinction between source-reported, EIS reconstruction, and reviewer-derived results.

## Acceptance by EIS

EIS may accept the review only after checking the source locators, independently reproducing key derivations, and resolving material objections. A reviewer recommendation is not an EIS machine verdict.

**Current assignment state: READY / NOT DISPATCHED.**
