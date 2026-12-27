# EIS-LEARNING-EVIDENCE-CONTRACT-001 — Learning Evidence and Assessment Receipt

**Status:** proposed contract; schema draft  
**Purpose:** define what is submitted, independently checked, preserved, and eligible for human acceptance.

## 1. Core rule

A conversation is not a learning artifact. A mentor's approval is not an examination result. A passing evidence check is not automatically institutional credit.

The record must distinguish:
- what the learner was asked to demonstrate;
- what artifact the learner submitted;
- what assistance and tools were used;
- what an independent examiner actually checked;
- what result was produced;
- whether a human authority accepted the milestone.

## 2. Evidence classes

Use explicit provenance labels:
- `LEARNER_AUTHORED`
- `AI_ASSISTED`
- `TOOL_GENERATED`
- `SOURCE_REPORTED`
- `DERIVED`
- `SIMULATED`
- `FORMALLY_VERIFIED`
- `MEASURED`
- `UNKNOWN`

Multiple labels may apply to different components of one submission. Do not label an entire submission `LEARNER_AUTHORED` if generated code or text materially contributed.

## 3. Assessment outcomes

Examiner outcome:
- `PASS` — all mandatory rubric criteria passed with referenced evidence.
- `REVISION_REQUIRED` — remediable criteria not met or evidence incomplete.
- `INCONCLUSIVE` — examiner could not determine the result.
- `BLOCKED` — a required source, tool, permission, or environment was unavailable.
- `REJECT` — evidence demonstrates a material contradiction or failed mandatory criterion.

These are examiner findings, not credential decisions.

## 4. Required receipt fields

A receipt must bind:
- pseudonymous learner ID;
- assignment ID and version;
- curriculum/lesson version (prefer immutable Git commit);
- rubric ID and version;
- submission artifact references and cryptographic digests;
- assistance and tool provenance;
- examiner identity/service and version;
- checks executed, outputs, and reasons;
- outcome and timestamp;
- receipt schema version;
- human review decision, if one exists, recorded separately.

A missing or unknown fact must remain explicitly unknown or absent according to the schema. Never replace unknown with zero, false, or an invented default.

## 5. Examiner independence

The examiner receives:
- frozen submission bytes or immutable artifact references;
- assignment and curriculum version;
- rubric version;
- assistance declaration and relevant toolchain metadata.

The examiner must not treat mentor praise, hidden model state, or a mentor-generated score as evidence. Where feasible, the examiner independently reruns calculations/tests and asks for a short oral or written explanation of the learner's reasoning.

For a pilot, use a distinct examiner process and frozen submission. Different model vendors are useful but not required to establish process separation; independence is established by access controls, frozen inputs, reproducibility, and auditability.

## 6. Human decision

The receipt's machine outcome must not itself set `ACCEPTED`. Human acceptance is a separate record containing:
- authorized reviewer role;
- decision;
- rationale or rubric references;
- timestamp;
- appeal route.

No accredited credit, grade, credential, or placement decision is issued by the proposed pilot.

## 7. Integrity and replay

- Hash exact submitted bytes; record algorithm and digest.
- Preserve immutable curriculum, assignment, rubric, and examiner versions.
- Bind all test outputs to the submission digest and toolchain.
- Make retries idempotent by stable task/submission identity.
- Preserve failed, blocked, and inconclusive outcomes, not only passes.
- Corrections create a new submission/receipt version; do not rewrite history.
- A digest proves byte identity, not authorship, correctness, or learning.

## 8. Appeal and correction

Learners may request clarification, correct factual metadata, submit a revision, or appeal an examiner result to a human educator. A corrected receipt supersedes the prior active view but does not erase the audit history unless a valid deletion request requires removal under the applicable retention policy.

## 9. Pilot acceptance rule

For the MZI 101 pilot, PASS requires the learner independently to:
1. distinguish field amplitude from optical power;
2. identify the declared MZI coupler convention and assumptions;
3. calculate the two output powers at the assigned phase points;
4. explain why ideal lossless power conservation is not a measurement claim;
5. answer one changed phase or input condition without copying the mentor's worked example.

The examiner must reproduce the numerical reference results. A human educator reviews the receipt before the milestone is marked accepted.
