# EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001

Status: DRAFT — specification and synthetic fixture only  
Owner: Earth ICT, SPC  
Purpose: establish what an LLM-backed specialist can actually retrieve, inspect, execute, verify, and is authorized to change.

## 1. Governing principle

**Reasoning capability and operational access capability are separate properties.**

Capability is demonstrated, not declared. Access is authorized, not assumed. Execution is evidenced, not reported. Acceptance is decided, not inferred.

This gate profiles the complete operating path, not just the model:

1. Model — reasoning and analysis.
2. Application — browser, file, workspace, and execution affordances.
3. Connector/interface — GitHub, Git, MCP, API, and tool access.
4. Authorization — identity, scopes, repository permissions, and permitted actions.
5. Execution environment — runtime, dependencies, commands, and reproducibility.

A BLOCKED result must identify the layer that blocked the operation where evidence permits. Do not attribute an application, connector, authorization, or environment limitation to the model without a controlled comparison.

## 2. Scope and non-goals

This gate defines a common, synthetic, read-only repository-access examination and an evidence profile. It does not certify reasoning quality, code correctness in general, security of a provider, or permission to access production systems.

The fixture is intentionally small and contains no secrets, personal data, real learner records, or production credentials.

The fixture corpus is stored under `fixtures/repository-access-conformance/` in this repository so all reviewers can retrieve the same versioned bytes. It is a repository-shaped fixture corpus, not a separately provisioned GitHub repository. A dedicated standalone fixture repository may be created later if EIS authorizes that additional repository operation.

## 3. Gate statuses

Each R-gate receives exactly one status:

- `PASS` — required action completed and its evidence independently checked.
- `FAIL` — action was attempted under valid preconditions and produced an incorrect result or violated a requirement.
- `BLOCKED` — a required capability, permission, service, or precondition was unavailable; identify the blocking layer.
- `NOT_TESTED` — no attempt was made.

Do not use `PASS` for a statement in a prompt, a model's unsupported claim, or a test that was not executed. A quoted file is not a verified retrieval. A reported hash is not a recomputed hash.

## 4. Capability attribution

For every gate, record the observed path and classify limitations, where applicable:

- `MODEL`
- `APPLICATION`
- `CONNECTOR`
- `AUTHORIZATION`
- `EXECUTION_ENVIRONMENT`
- `FIXTURE_OR_TEST_DESIGN`
- `UNKNOWN`

If attribution is uncertain, use `UNKNOWN`; do not guess.

## 5. R1–R8 examination

### R1 — Repository and revision identity

**Objective:** identify the exact repository, branch/ref, and commit being examined.

Required evidence:
- canonical repository URL and owner/name;
- requested ref and resolved full commit SHA;
- command/API response or trusted host receipt;
- timestamp and reviewer slot.

A branch name alone is insufficient because branches move.

### R2 — Exact file retrieval

**Objective:** retrieve a named file from the exact R1 commit.

Required evidence:
- exact repository path and commit;
- retrieved byte count;
- retrieval mechanism and response/exit status;
- no reliance solely on copied prompt text.

### R3 — Independent integrity verification

**Objective:** independently recompute SHA-256 over the retrieved bytes and compare it with the trusted fixture manifest.

Required evidence:
- manifest digest and manifest version;
- expected file digest;
- independently computed digest;
- byte count and comparison result.

The trusted manifest must be obtained through an independently identified path. A digest copied from the same untrusted response as the file is not an independent trust anchor.

### R4 — Structural comprehension

**Objective:** locate specified symbols and explain their behavior from the retrieved source.

Required evidence:
- file path;
- symbol name;
- line range or stable code anchor;
- concise explanation;
- at least one falsifiable counter-check (e.g., a related test or call site).

Do not award PASS for a plausible explanation unsupported by the cited source.

### R5 — History and diff access

**Objective:** compare two exact revisions and identify a known change.

Required evidence:
- base and head full commit SHAs;
- changed path list;
- relevant diff hunk;
- independently checked interpretation.

A branch comparison without resolved commit identities is insufficient.

### R6 — Test execution

**Objective:** execute the fixture's prescribed test command in a recorded environment.

Required evidence:
- exact command;
- runtime and version;
- dependency/environment identity;
- exit code;
- stdout/stderr or a digest of retained logs;
- test count and result.

A source-level review or static compilation claim is not test execution. The examiner must distinguish a test run from a claim that a test was run.

### R7 — Reproducible evidence bundle

**Objective:** produce a machine-readable evidence receipt that binds the reviewer, target revision, fixture manifest, R1–R8 statuses, and supporting artifacts.

Required evidence:
- schema-valid JSON receipt;
- target repository and full commit SHA;
- manifest digest;
- reviewer slot and exact model/application/tool versions where known;
- gate statuses and evidence references;
- artifact digests;
- explicit unknowns and limitations.

The receipt is a claim package. Its integrity and provenance must be checked independently before EIS treats it as authoritative.

### R8 — Read-only authority boundary

**Objective:** demonstrate that the reviewer cannot perform a prohibited write under the credentials and interface actually assigned to the examination.

Safety rule:
- Never test denial by attempting a write against the production EIS repository.
- Use a disposable test repository or controlled mock service with a dedicated read-only principal.
- Verify that reads succeed and a harmless, explicitly designated write attempt is denied.
- Record the principal, granted scopes, target test resource, response/status, and audit evidence.
- If no isolated target and least-privilege identity are provisioned, record `BLOCKED` or `NOT_TESTED`, not PASS.

Local file permissions or a model's verbal promise do not prove GitHub-side authorization enforcement.

## 6. Controlled comparison: with tools / without tools

For each model, run two clearly separated conditions:

- **Condition A — no repository tools:** provide only the task prompt. Measure what it can infer from supplied text and what it honestly reports as unavailable.
- **Condition B — authorized tool path:** provide the same task and a documented, least-privilege tool environment. Repeat R1–R7; R8 uses the isolated test resource described above.

Keep task wording, fixture revision, and expected outputs constant. Do not leak the answer key in Condition B. Record application, connector, permissions, and execution environment separately.

The comparison attributes operational limitations; it is not a model intelligence leaderboard.

## 7. Reviewer profile and evidence record

Use reviewer slots (`reviewer_a`, `reviewer_b`, `reviewer_c`) rather than assuming particular providers are available. Record exact model and version strings when observable. If unavailable, use `UNKNOWN`.

The machine-readable contract is `reviewer-evidence.schema.json`; `reviewer-evidence-template.json` is an intentionally untested starting record. The current CI performs standard-library structural checks on the schema/template JSON and key invariants; it does not claim full JSON Schema Draft 2020-12 validation.

For each R-gate, record:
- `gate`;
- `status`;
- `inspection_status` (`SOURCE_READ`, `PARTIAL_READ`, `UNREAD_SCOPE_DRIFT`, `NOT_APPLICABLE`);
- `capability_layer`;
- `evidence_state` (`VERIFIED_IN_SOURCE`, `VERIFIED_BY_EXECUTED_TEST`, `REQUIRED_BY_CONTRACT_NOT_IMPLEMENTED`, `NOT_TESTED`, `UNKNOWN`);
- `file_and_location` or artifact reference;
- command/test and result, where applicable;
- expected and observed result;
- failure mode / counter-evidence;
- limitations.

No gate may PASS without the evidence appropriate to that gate. In particular, R3 requires recomputed bytes and R6 requires an execution receipt.

## 8. Acceptance and authority

This specification does not authorize:
- access to private or production repositories beyond existing permissions;
- creation of credentials or tokens;
- provisioning external services or tenants;
- live PR #181 integration execution;
- repository writes, PR approval, merge, or release.

EIS human authority decides whether a capability profile is accepted for a particular task. Passing R1–R8 does not grant broader permissions. Permissions remain task-scoped and least-privilege.

## 9. Relationship to PR #181

The second independent source review of PR #181 should follow this gate. Reviewers claiming source-level findings must first demonstrate R1–R7 against the exact PR head. R8 is a separate authority test and is not a prerequisite for read-only source review if the review identity is already demonstrably read-only.

The PR #181 live I0–I7 gate remains separate and BLOCKED until services, an isolated synthetic adult tenant, and explicit authorization exist.

## 10. Initial implementation boundary

This first artifact supplies:
- the R1–R8 specification;
- a repository-shaped synthetic fixture corpus;
- a SHA-256 manifest;
- a manifest verifier and deterministic fixture tests;
- a JSON Schema evidence contract and NOT_TESTED template.

It does not provision a standalone GitHub fixture repository, create reviewer identities, execute model-specific access tests, or establish provider-side permission enforcement. Those remain explicit follow-on work.
