# EIS-PHOTONICS-TEACHING-PILOT-001 — One Learner, One Mentor, One Examiner

**Status:** proposed pilot plan; not launched  
**Prerequisite:** review and approval of privacy, safeguarding, and human-oversight controls  
**Course:** EIS Photonics 101, MZI project  
**Pilot population:** one consenting adult learner only

## 1. Question

Can an individual AI mentor help a learner understand and independently explain the ideal Mach–Zehnder interferometer, while an independent examiner verifies the learner's work and a human educator retains acceptance authority?

This pilot tests the teaching and evidence workflow. It does not test AI tutoring at scale, academic accreditation, or photonic hardware.

## 2. Frozen learning source

Use the current EIS Photonics Learning Path and MZI Project 001 from a pinned Git commit. The assignment and rubric must be versioned and frozen before the learner starts. If the curriculum changes during the pilot, create a new assignment version rather than silently changing the active one.

## 3. Learning objectives

By the end of the pilot, the learner can:
- explain coherent field amplitude, phase, and interference;
- distinguish field amplitude from optical power;
- draw and label the two couplers, two arms, phase shifter, input, and output ports;
- use the declared ideal coupler convention;
- calculate output powers at five specified phase values;
- explain the lossless-unitary assumption and its limits.

## 4. Assignment

Using the ideal MZI convention in MZI Project 001:
1. Explain in the learner's own words how differential phase changes the output.
2. Calculate output powers at (phi=0,pi/2,pi,3pi/2,2pi).
3. Show that the ideal model has (P_1+P_2=1).
4. State at least three reasons a real device may differ from the ideal model.
5. Solve one new phase value selected by the examiner, without access to the mentor's worked solution.
6. Include a brief assistance declaration.

The learner may use a calculator or approved notebook, but must identify the tool and retain enough working for reproduction.

## 5. Mentor workflow

The mentor:
- discloses that it is an AI;
- identifies the pinned lesson and assignment;
- starts with diagnostic questions;
- teaches using Socratic prompts and worked examples;
- gives formative feedback against the objectives;
- helps the learner prepare a provenance declaration;
- does not issue a pass/fail result or write the final submission as if it were the learner's unaided work.

## 6. Independent examination

The examiner receives a frozen submission, assignment, rubric, and assistance declaration. It:
- checks equations and phase-point calculations;
- reproduces the reference outputs;
- checks the explanation distinguishes field and power;
- asks the changed-condition question;
- records each rubric criterion with a reason and evidence pointer;
- returns PASS, REVISION_REQUIRED, INCONCLUSIVE, BLOCKED, or REJECT.

The examiner must not rely on the mentor's score. If the examiner cannot reproduce a result, it records the failure and blocks acceptance.

## 7. Human review

A human educator reviews:
- the learner's explanation;
- the examiner receipt and reproducibility evidence;
- any disagreement, ambiguity, or appeal.

Only the designated human authority may mark the pilot milestone accepted. The pilot does not award credit or a credential.

## 8. Privacy and participant safeguards

- Enroll an adult volunteer only for this first pilot.
- Use a pseudonymous learner ID.
- Keep identity mapping, raw conversation, drafts, and private notes out of the public repository.
- Do not collect health, disability, demographic, or other sensitive information for this pilot.
- Obtain informed consent describing AI use, data storage, retention, human review, and withdrawal.
- Allow withdrawal without penalty and provide a human contact.
- Publish no learner artifact or result without separate explicit consent and sanitization.
- Define retention and deletion behavior before data collection.

No minor participation is in scope. Any later minor-facing pilot requires a separate safeguarding, consent, privacy, and educator-supervision review.

## 9. Pilot success criteria

The pilot is successful only if:
- the mentor follows the pinned lesson and does not alter the rubric;
- the learner can independently explain the principle and solve the changed-condition question;
- the examiner reproduces the numerical results from the frozen submission;
- the receipt binds the exact assignment, rubric, submission digest, examiner, and result;
- the human reviewer can understand and accept or reject the evidence;
- private learner data remains private;
- the workflow can be repeated after changing the mentor model/provider.

A friendly interaction or high learner satisfaction alone is not a pass.

## 10. Stop conditions

Stop the pilot if:
- private data is exposed or access boundaries fail;
- the mentor misrepresents itself as human or claims authority it does not have;
- the examiner cannot access the frozen submission or rubric;
- the learner feels pressured, confused about AI identity, or unable to request human support;
- the data-retention or withdrawal process is not operational.

## 11. Pilot outputs

Expected artifacts:
- pinned assignment and rubric;
- synthetic workflow test;
- learner submission in private storage;
- examiner receipt;
- human review record;
- short retrospective with limitations and unresolved risks.

The private learner submission and review record are not committed to this public repository by default.
