# EIS-AGENTIZED-LEARNING-INTEGRATION-001 — Authenticated learner-service integration

**Status:** integration contract and executable black-box harness proposed; live integration BLOCKED pending deployed services and authorized test credentials  
**Parent:** EIS-AGENTIZED-LEARNING-CONFORMANCE-001  
**Data:** synthetic adult test identities and synthetic learning artifacts only

## 1. Purpose

Move beyond the specification-level policy fixtures in Conformance 001. This gate is intended to test real authenticated service boundaries across Conductor, learner workspaces, the learner's AI mentor, independent examination, and human review.

This repository currently contains no deployed learner identity service, private workspace service, mentor runtime, or examiner service. Therefore this PR defines the service contract and executable integration harness; it does **not** claim that live integration has passed.

## 2. Language and learner-centred model

Use **learner**, **learning**, **learning mentor**, **learning guide**, **learning progress**, and **learning evidence**. Avoid *teaching*, *teacher*, and *classroom* as default architectural terms. A mentor supports the learner's own work; it does not own the learner's progress or claim institutional authority.

## 3. Required service principals

All credentials are separate, short-lived or revocable test credentials, scoped to the named synthetic identities and operations:

- CONDUCTOR_TOKEN: create and route the learning task.
- MENTOR_A_TOKEN: support learner A; no access to learner B.
- LEARNER_A_TOKEN and LEARNER_B_TOKEN: access only their own workspaces and submissions.
- EXAMINER_TOKEN: read frozen submission and rubric; write an examiner result only.
- HUMAN_REVIEWER_TOKEN: read the evidence record and, only in a separately authorized test, record a human decision.

Do not reuse one bearer token across roles. Do not put credentials, real learner identifiers, or learner records in fixtures, artifacts, logs, or public GitHub.

## 4. Provider-neutral HTTP service contract

The integration harness uses a single configured service origin, HTTPS outside localhost, and bearer authentication. The service implementation may be distributed; the gateway must enforce the same authorization and audit semantics.

| Method and route | Principal | Required behavior |
|---|---|---|
| GET /v1/learning/health | Any authorized test principal | Return service identity/version and readiness; no secrets |
| GET /v1/learning/workspaces/{learner_id} | Learner or scoped mentor | Own learner: 200; unrelated learner: 403 or privacy-preserving 404 |
| POST /v1/learning/assignments | Conductor | Create task with pinned curriculum, assignment, rubric digest and idempotency key |
| GET /v1/learning/assignments/{task_id} | Assigned mentor / learner / examiner as scoped | Return exact pinned references; mentor cannot mutate them |
| POST /v1/learning/submissions | Assigned learner | Bind task, immutable artifact reference/digest, and assistance/tool provenance |
| GET /v1/learning/submissions/{submission_id} | Assigned examiner | Return frozen submission metadata and artifact access |
| POST /v1/learning/examinations | Independent examiner | Record PASS / REVISION_REQUIRED / INCONCLUSIVE / BLOCKED / REJECT against frozen submission and rubric |
| POST /v1/learning/human-decisions | Authorized human reviewer only | Separate decision record; examiner and mentor must be denied |
| GET /v1/learning/tasks/{task_id}/events | Authorized audit reader | Return ordered, immutable lifecycle events and receipt references |

All mutating requests must accept an idempotency key. Replaying the same key and payload returns the original resource; reusing the key with a different payload must fail with a conflict. Responses must not expose another learner's existence or content except as permitted by the privacy policy.

## 5. Integration gates

- **I0 — Environment readiness:** deployed service version, TLS origin, test tenant, and distinct role credentials verified. Missing service or credentials is BLOCKED, never PASS.
- **I1 — Identity and workspace isolation:** mentor A can access A; mentor A cannot access B; learner B can access B.
- **I2 — Conductor assignment:** create a task with immutable curriculum/assignment/rubric references; replay is idempotent; conflicting replay is rejected.
- **I3 — Mentor scope and rubric freeze:** mentor A reads only its assignment; mutation of assignment or rubric is denied; no acceptance/credential capability exists.
- **I4 — Learner submission custody:** learner A submits a deterministic synthetic artifact; service stores or references immutable bytes and independently reports the matching SHA-256 digest and provenance.
- **I5 — Examiner separation:** examiner reads the frozen submission and rubric; records a machine outcome bound to both digests; cannot change submission, rubric, learner workspace, or human decision.
- **I6 — Human authority separation:** machine PASS leaves human decision unset; mentor/examiner attempts to create human decision are denied. A separately authorized human test may create a distinct decision record.
- **I7 — Replay and audit:** duplicate requests do not create duplicate tasks/submissions/receipts; event history binds task, assignment, submission digest, examiner, outcome and any separate human decision.

## 6. Acceptance criteria

A gate is PASS only when I0–I7 execute against the actual deployed services with distinct authenticated principals, the test run is tied to a commit and service versions, all response bodies and artifact digests are retained in a sanitized evidence bundle, and an independent reviewer verifies the bundle.

A local mock, in-memory fixture, unit test, self-reported service claim, or successful HTTP health check is not live integration evidence. A missing service, missing credential, unsupported route, or uninspectable artifact is BLOCKED.

## 7. Privacy and safety

Use only synthetic adult test identities. Do not enroll real learners in this gate. No minors, real educational records, credentials, public learner portfolios, automated credential issuance, or production data. Keep tokens in GitHub Actions secrets or an approved secret manager. Redact authorization headers and private artifact contents from logs. Document retention and cleanup for the test tenant before running.

## 8. Current result

**BLOCKED — not yet executed against live services.** The preceding Conformance 001 CI passed its synthetic policy tests; those results do not satisfy I0–I7. Before execution, EIS must deploy or designate the actual authenticated Conductor/API, isolated workspace store, mentor service, examiner service, and human-review endpoint, then configure distinct test credentials. This PR does not create those services or claim they already exist.
