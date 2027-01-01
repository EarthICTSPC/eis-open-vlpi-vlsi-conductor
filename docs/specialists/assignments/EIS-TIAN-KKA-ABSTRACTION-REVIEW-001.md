# EIS-TIAN-KKA-ABSTRACTION-REVIEW-001 — Independent Review Assignment

**Status:** READY FOR REVIEW — NOT DISPATCHED  
**Parent:** EIS-TIAN-SOURCE-TO-LEAN-TRACEABILITY-001  
**Authority:** Reviewers provide findings; EIS retains acceptance and merge authority.

## Objective

Review the proposed abstraction layers in `docs/architecture/EIS-TIAN-KKA-ABSTRACTION-REVIEW-001.md` before implementation or changes to existing Lean semantics.

## Review scope

1. Complex optical field versus intensity.
2. Tian's coefficient-one printed operator versus EIS's coefficient-two cross term and detector output.
3. Encoding maps versus physical drive response.
4. Raw score, encoded score, weight, detector output, and value operand.
5. Main-text Eq. (2) two-interference candidate versus SI-13 Algorithm 3 interference-then-α×V candidate.
6. Tensor dimensions, operand orientation, units, normalization, and composition.

## Required questions

- Are the proposed types sufficient to prevent category errors?
- Is the factor-of-two relation stated without overclaiming detector equivalence?
- What is the smallest type/interface set that preserves the source distinctions?
- Which operations should be partial, parameterized, or explicitly UNKNOWN?
- Can both candidate KKA paths be represented without assuming equivalence?
- What counterexamples expose unsafe coercions or hidden assumptions?
- What additional source locator or physical premise is required for each proposed theorem?

## Deliverables

- Proposed type signatures / Lean pseudocode.
- Source-to-abstraction mapping table.
- At least three adversarial examples.
- Unit and tensor-shape review.
- List of assumptions, unresolved issues, and suggested revisions.
- Statement of what was personally checked versus inferred.

## Restrictions

- No repository edits by reviewers.
- No Lean theorem semantic changes.
- No claims that α is SoftMax or that the two source paths are equivalent without evidence.
- No physical, energy, performance, or fabrication claims from ideal algebra.
- Do not issue a Conductor machine verdict.

**Review disposition:** ACCEPT / REQUEST REVISION / INCONCLUSIVE, with reasons.
