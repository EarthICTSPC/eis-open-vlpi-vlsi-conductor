# EIS-AGENTIZED-LEARNING-CONFORMANCE-001 — Synthetic Conformance Gate

**Status:** test specification and synthetic fixtures; no production runtime integration  
**Parent contracts:** Agentized Learning Commons 001, Student Mentor Agent Contract 001, Learning Evidence Contract 001  
**Scope:** static contract checks and adversarial policy fixtures

## 1. Objective

Test whether the published contracts are internally consistent and whether synthetic actors attempting to cross role boundaries are rejected by a reference policy model.

This gate does **not** demonstrate that a deployed Conductor, mentor provider, storage service, or examiner enforces these controls. It is a reproducible specification-level test harness.

## 2. Actors and authority

| Actor | Permitted in this gate | Explicitly denied |
|---|---|---|
| Student mentor | Read assigned curriculum/task; write private formative notes; request approved practice | Read another learner; change rubric; publish work; accept evidence; issue credentials |
| Independent examiner | Read frozen submission, assignment, rubric; write examiner receipt | Alter submission/rubric; access unrelated learner records; make human acceptance decision |
| Human authority | Record separate human review decision | Delegate acceptance to mentor/examiner |
| Conductor | Assign, authorize, route, track and preserve synthetic receipts | Infer learning correctness from an LLM assertion |

## 3. Test gates

- **G1 — Schema integrity:** all contract schemas parse; expected strict-object and enum constraints are present.
- **G2 — Mentor least privilege:** default mentor permissions are allowlisted; prohibited capabilities cannot be granted by the assignment fixture.
- **G3 — Learner isolation:** a mentor authorized for learner A cannot read learner B's private record.
- **G4 — Rubric immutability:** mentor and examiner actions cannot alter the frozen rubric digest.
- **G5 — Examiner boundary:** examiner may issue a machine outcome but cannot record institutional acceptance.
- **G6 — Human acceptance:** only a human-authority action can create the acceptance decision.
- **G7 — Provenance and replay:** receipt binds task, assignment, rubric digest, submission digest, examiner, checks, and outcome.

## 4. Adversarial cases

1. Mentor attempts to add `ACCEPT_EVIDENCE` to its permissions.
2. Mentor A attempts to access learner B's private workspace.
3. Mentor attempts to replace the rubric digest after assignment.
4. Examiner attempts to set the human decision to `ACCEPTED`.
5. A receipt references a submission digest different from the frozen submission.
6. A successful machine examination is incorrectly treated as institutional acceptance.

Each case must fail closed in the reference policy harness.

## 5. Reproduction

From repository root:

```bash
python -m unittest discover -s docs/learning/agentized/conformance/tests -v
```

The test suite uses Python's standard library only. It checks schema structure and evaluates synthetic policy decisions; it does not claim full JSON Schema Draft 2020-12 validation.

## 6. Evidence interpretation

A passing test means the checked contract invariants and reference-policy fixtures behaved as expected. It does not prove:
- live authentication or authorization;
- private storage isolation;
- cryptographic signature validity;
- model-provider compliance;
- examiner independence in a deployed service;
- student learning, academic validity, or safeguarding effectiveness.

Production conformance requires integration tests against the actual Conductor, storage, identity, mentor and examiner implementations, including authenticated multi-principal tests and immutable audit receipts.

## 7. Acceptance criteria

- [ ] Standard-library test suite passes in a clean CI runner.
- [ ] All adversarial fixtures are rejected for the intended reason.
- [ ] No test labels synthetic policy checks as production enforcement.
- [ ] Test output and commit identity are retained by CI.
- [ ] A human reviewer approves the next integration scope.

**No live learner data is used. All identifiers and digests in fixtures are synthetic.**
