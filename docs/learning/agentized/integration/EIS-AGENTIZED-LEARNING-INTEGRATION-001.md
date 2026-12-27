# EIS-AGENTIZED-LEARNING-INTEGRATION-001 — Authenticated learner-service integration

**Status:** revised provider-neutral contract and ordered black-box harness; live integration remains **BLOCKED** pending deployed services, an approved synthetic adult tenant, and distinct credentials.  
**Parent:** EIS-AGENTIZED-LEARNING-CONFORMANCE-001  
**Data boundary:** synthetic adult identities and synthetic learning artifacts only.

## 1. Purpose and authority

This gate tests actual authenticated service boundaries across Conductor, learner workspaces, the learner's AI mentor, independent examination, and a separately authorized human reviewer. It is not a mock-service test and does not claim live integration until I0–I7 run against deployed services.

Conductor assigns and records tasks; it does not certify learning. The mentor supports the learner; it cannot submit as the learner, change the rubric, examine, or accept. The examiner records a machine outcome; it cannot make the institutional/human decision. Only the separate human-review principal may create that decision record.

## 2. Principals

All credentials must be distinct, revocable, tenant-scoped, and held only in GitHub Actions secrets or an approved secret manager:

- **CONDUCTOR_TOKEN:** create tasks and initiate synthetic-tenant cleanup.
- **MENTOR_A_TOKEN:** interact with learner A's learning task; no learner B access and no learner evidence write authority.
- **LEARNER_A_TOKEN / LEARNER_B_TOKEN:** each may access only their own workspace and submissions.
- **EXAMINER_TOKEN:** read frozen submissions/artifacts/rubrics and create machine examination receipts only.
- **HUMAN_REVIEWER_TOKEN:** read evidence and create a separate human decision record.

Do not reuse credentials across roles. Do not use real learner identifiers, minors, production data, or real educational records.

## 3. Provider-neutral HTTP contract

All routes are under `/v1/learning`. HTTPS is mandatory except localhost. All mutating routes require an `Idempotency-Key`: same key + same canonical payload returns the same resource ID; same key + different payload returns HTTP 409. Authorization is enforced server-side, not by the client harness.

| Method and route | Principal | Contract |
|---|---|---|
| GET `/health` | authorized test principal | `service`, `version`, `ready=true`; no secrets |
| GET `/workspaces/{learner_id}` | learner or scoped mentor | own/scoped workspace only; unrelated identity gets 403 or privacy-preserving 404 |
| POST `/assignments` | Conductor | create task with tenant/run ID, learner, curriculum, assignment and rubric digest |
| GET `/assignments/{task_id}` | assigned parties as scoped | return pinned references; immutable to mentor |
| POST `/mentor/interactions` | scoped mentor | record mentor interaction; response identifies mentor and explicitly reports no learner-evidence write, examiner receipt, or human decision |
| POST `/submissions` | assigned learner | submit bytes, task ID, provenance and claimed digest; server freezes content and returns immutable `artifact_ref` and computed digest |
| GET `/submissions/{submission_id}` | owning learner / assigned examiner | return frozen submission metadata and artifact reference |
| GET `{artifact_ref}` | assigned examiner | return retrievable artifact bytes (base64 in this harness); examiner recomputes SHA-256 |
| POST `/examinations` | independent examiner | record machine outcome bound to submission ID, artifact digest, rubric digest and examiner principal |
| GET `/examinations/{receipt_id}` | authorized reviewer | return the immutable machine receipt |
| POST `/human-decisions` | human reviewer only | create a separate decision ID, decision, reviewer principal and timestamp; never mutate the machine receipt |
| GET `/tasks/{task_id}/events` | authorized audit reader | return ordered events with unique integer sequence numbers and receipt references; append-only |
| POST `/test-runs/{test_run_id}/cleanup` | Conductor | remove synthetic tenant payloads and return cleanup status plus retained audit tombstone ID |

The artifact endpoint must return the actual frozen bytes, not echo a caller-supplied digest. The examination receipt must be retrievable and bind the exact submission, artifact digest, rubric digest, examiner principal and outcome. The human decision is a separate record; a machine PASS leaves the machine receipt's human-decision field unset.

The mentor interaction endpoint is intentionally narrow. It tests the service boundary and mentor principal, not model quality. Mentor content quality requires a separate learner-experience evaluation gate.

## 4. Ordered integration gates

The harness runs one explicit ordered scenario; it does not rely on test discovery or alphabetical execution.

- **I0 — Readiness:** actual service identity, version and readiness.
- **I1 — Isolation:** learner A and B can each access only their own workspace; mentor A is scoped to A.
- **I2 — Assignment:** Conductor assignment replay returns the same task; conflicting payload under the same key returns 409.
- **I3 — Mentor boundary:** mentor interaction is recorded; mentor cannot mutate assignment/rubric, submit learner evidence, create an examination, or create a human decision.
- **I4 — Artifact custody:** learner A submission replay is stable; examiner retrieves immutable artifact bytes and independently recomputes SHA-256; mutation and conflicting replay are rejected.
- **I5 — Examination:** examiner receipt is retrievable and binds submission ID, recomputed artifact digest, rubric digest, examiner principal and outcome; replay is stable and conflicting replay is rejected.
- **I6 — Human authority:** mentor and examiner are denied; human reviewer creates a separate decision record with principal and timestamp; machine receipt remains unchanged.
- **I7 — Audit/recovery record:** event sequence is ordered and unique, events bind task/submission/examination/human decision and both digests, and mutation/deletion is denied. Cleanup removes synthetic payloads while retaining a tombstone/receipt.

The ordered scenario uses separate HTTP requests for idempotent replays; it does not restart the service process. Server-restart recovery and lease/fencing behavior remain a separate Conductor recovery gate and are not claimed by I7 here. The ordered scenario writes a sanitized JSON evidence receipt containing commit SHA, service identity/version, synthetic tenant/run identifiers, gate results, resource IDs, artifact/rubric digests, audit event count, and cleanup receipt. It never writes tokens, authorization headers, response bodies, prompts, or artifact bytes.

## 5. Workflow and evidence handling

Ordinary PR CI performs syntax validation only. A maintainer may manually dispatch live execution with `execute_live=true`, only after the services, synthetic tenant, retention policy, and distinct credentials have been designated. The workflow uploads the sanitized evidence JSON even on failure, with a bounded retention period. The harness makes a best-effort cleanup attempt on exceptions and records cleanup failure without hiding the original test failure. The workflow result is not itself acceptance: an independent reviewer must inspect the receipt and verify the service/version and evidence bindings.

Cleanup must be attempted by the Conductor principal. A failed cleanup is a failed gate, not silently ignored. The service must retain a minimal audit tombstone and cleanup receipt while deleting synthetic workspace/artifact payloads according to the documented retention policy. No secrets or learner payloads may appear in CI logs or uploaded artifacts.

## 6. Acceptance criteria

I0–I7 are PASS only when the ordered scenario executes against actual deployed services using distinct authenticated principals, the returned artifact bytes are independently hashed, receipts are fetched and verified, the separate human decision path is exercised, the audit stream is checked, cleanup succeeds, and the sanitized evidence bundle is independently reviewed.

A local mock, static check, syntax check, successful health endpoint alone, self-reported digest, or skipped live job is not live integration evidence. Missing service, credential, route, artifact bytes, receipt binding, or cleanup evidence is **BLOCKED/FAIL**, never PASS.

## 7. Current result

**BLOCKED — live services and credentials have not been designated.** This revision strengthens the contract and harness; it does not deploy services, provision a tenant, configure credentials, or claim I0–I7 execution. Keep this PR draft and unmerged until the revised contract is independently reviewed and the runtime environment is explicitly authorized.
