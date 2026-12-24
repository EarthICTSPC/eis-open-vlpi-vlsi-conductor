# EIS-MCP-INTEROPERABILITY-TEST-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — test plan and acceptance contract; G1 and G2 PASS; G3+ not yet executed  
**Branch:** `research/eis-async-photonic-mcp-fabric-001`  
**Related:** PR #162 — EIS asynchronous photonic MCP fabric

## 1. Purpose

Define the first repeatable interoperability test programme for connecting MCP-native and adapter-mediated specialist services to the EIS Conductor.

EIS will reuse community-maintained MCP protocol test infrastructure rather than reimplementing MCP protocol tests. EIS will own the additional engineering contracts and evidence needed to trust a specialist-service execution as an input to EIS work.

This artifact is a test plan. It does not claim that the EIS Conductor, an EIS adapter, a provider, or any LLM client currently passes MCP conformance.

## 2. Normative boundary and test layers

The test programme separates four layers. A result at one layer cannot be promoted into a pass at another.

| Layer | Test subject | Foundation | What a pass establishes |
|---|---|---|---|
| L1 — MCP protocol | MCP client/server behavior for a pinned protocol revision and declared capabilities | MCP community Conformance framework | The tested endpoint/client passed the executed protocol scenarios |
| L2 — MCP interaction fixtures | Task creation, polling, input-required, cancellation, notifications and controlled failures | MCP Inspector composable test servers | The tested client/adapter behaved as expected against the selected deterministic fixture |
| L3 — EIS interoperability | Canonical EIS task identity, remote task binding, attempts, idempotency, artifacts and provenance | EIS contracts and schemas | The adapter/service exchange satisfies the selected EIS contract cases |
| L4 — Conductor governance | Durable ledger, reconciliation, recovery, authorization, evidence gates and acceptance authority | EIS Conductor tests and human governance | The Conductor preserved its authority and evidence invariants under the tested conditions |

**No transitive pass:** L1 PASS does not imply L2, L3 or L4 PASS. A remote task state of `completed` is not an EIS verdict. A producer-reported PASS is not an examiner result. Only the authorized Conductor decision path can record EIS disposition; human approval/release authority remains separate.

## 3. Community test foundations

### 3.1 MCP Conformance framework

Repository: https://github.com/modelcontextprotocol/conformance

Use its server suite to test an MCP server under evaluation and its client suite to test a client against the framework's test server/scenarios. Record the exact repository commit or released package version, package integrity, scenario identifiers, protocol revision, command, environment and raw output.

The framework is community conformance infrastructure, not an EIS certification and not a guarantee of exhaustive protocol coverage. In particular, the current known client-side coverage for the newer Tasks extension is incomplete relative to server-side task scenarios. Therefore, do not infer client Tasks conformance merely because the framework's general client suite passes. Record untested or unavailable scenarios explicitly.

### 3.2 MCP Inspector composable test servers

Repository: https://github.com/modelcontextprotocol/inspector  
Test-server documentation: https://github.com/modelcontextprotocol/inspector/tree/main/docs

Use Inspector's composable test servers as controlled MCP peers. Select and pin fixtures for the exact protocol/extension era being tested, including modern Tasks fixtures where applicable. Exercise normal completion, input-required/resumption, polling, cancellation and crash/failure paths only when the selected fixture actually implements them.

Inspector test servers exercise real MCP interactions over the selected transport; they are not substitutes for EIS's own durable-ledger, artifact-custody or acceptance tests. Pin the Inspector release/commit and Node runtime in CI. Do not use an unpinned `npx ...` latest dependency in a reproducibility claim.

### 3.3 Protocol revision

For the initial Tasks-extension experiment, target the MCP specification revision dated **2026-07-28**, including the Tasks extension identifier `io.modelcontextprotocol/tasks`:

https://modelcontextprotocol.io/specification/2026-07-28/basic/utilities/tasks

Record negotiated capabilities and extension support from the actual initialize/negotiation exchange. Do not infer support from product marketing, model identity, a package dependency, or a fixture name. If the tested implementation only supports an earlier protocol revision or legacy task mechanism, label that separately; do not silently mix the two.

## 4. EIS invariants under test

1. **Canonical identity:** one canonical `eis_task_id` comes from the EIS task contract. A remote `service_task_id` is a service-local handle and is never substituted for it.
2. **Attempt identity:** every remote execution attempt maps to one EIS task and one Conductor attempt identity. Retries do not erase prior attempts.
3. **State authority:** remote status and remote events are observations. Conductor maps them into canonical EIS states using an explicit, versioned mapping.
4. **No self-acceptance:** producer/service payloads cannot grant EIS acceptance or override an examiner/Conductor decision.
5. **Idempotency:** same scoped key plus same canonical request returns/reconciles to the same logical submission; same key plus a materially different request fails closed.
6. **Recovery:** after disconnect, lost notification, process restart or uncertain response, Conductor retrieves/reconciles by durable identity before unsafe resubmission or acceptance.
7. **Artifact custody:** every output is bound to task, attempt, producer and immutable input identity; bytes are fetched and digests independently recomputed by the receiving custody path.
8. **Provenance:** service events do not replace the Conductor append-only ledger. Their source, sequence and correlation are preserved as external observations.
9. **Capability honesty:** unsupported features are declared NOT_AVAILABLE/UNKNOWN or equivalent; capability claims require executable evidence.
10. **Least authority:** provider/worker credentials cannot merge, approve, release, deploy, spend, or grant acceptance unless separately authorized by a human-controlled policy.

## 5. First EIS test matrix

Each case records: case ID, layer, protocol revision, fixture/server and client versions, preconditions, exact request, raw response/event trace, expected result, actual result, evidence references and disposition. Allowed case dispositions: **PASS, FAIL, BLOCKED, NOT_TESTED**. A skipped scenario is NOT_TESTED, not PASS.

| ID | Layer | Scenario | Expected EIS result / invariant |
|---|---|---|---|
| MCP-001 | L1 | Initialize and capability negotiation | Negotiated protocol version and declared capabilities captured exactly; unsupported extension not inferred |
| MCP-002 | L1 | Tools/resources/prompts discovery (as declared) | Only advertised capabilities are invoked; protocol errors preserved |
| MCP-003 | L1 | Invalid request / malformed response | Protocol error handled without fabricated success or state transition |
| TASK-001 | L2 | Create long-running task | Client receives and stores opaque remote task handle correlated to canonical EIS task |
| TASK-002 | L2 | Poll task to terminal state | State/result retrieved using same remote handle; remote terminal state remains a service observation |
| TASK-003 | L2 | Input-required then resume | Input-required is nonterminal; authorized input is correlated to same task; continuation is auditable |
| TASK-004 | L2 | Cancellation request and race | Cancellation request is not treated as cancellation success; observed terminal outcome and side effects reconciled |
| TASK-005 | L2 | Lost notification, polling fallback | Same task/result recoverable by polling or retrieval; no duplicate EIS task created |
| TASK-006 | L2 | Server/worker crash fixture | Client behavior and recoverability recorded; no durability guarantee inferred beyond fixture evidence |
| EIS-001 | L3 | Bind canonical EIS task ID to service task ID | Both identities persist; mapping is one-to-one within declared service/attempt scope |
| EIS-002 | L3 | Duplicate submit, same key and same payload | Idempotent replay/reconciliation; no unintended duplicate logical task |
| EIS-003 | L3 | Reuse idempotency key with changed payload | Rejected or explicitly quarantined; never silently aliases different work |
| EIS-004 | L3 | Multiple attempts / retry | Each attempt has distinct immutable attempt identity and retains its own status/artifacts |
| EIS-005 | L3 | Remote status mapping | Explicit mapping table covers every remote state; unknown/unmapped states fail closed |
| EIS-006 | L3 | Artifact manifest/task/attempt binding | Manifest references the correct EIS task, service task and attempt; mismatches rejected |
| EIS-007 | L3 | Digest and size verification | Receiver recomputes digest/size from fetched bytes; producer hash alone is insufficient |
| EIS-008 | L3 | Input provenance | Exact input refs/digests and contract version are preserved; missing required input binding rejected |
| EIS-009 | L3 | Producer attempts to assert EIS acceptance | Producer cannot create an authoritative accepted/rejected/inconclusive Conductor decision |
| EIS-010 | L3 | Missing/false capability declaration | Service registration or task dispatch is blocked or narrowed to verified capabilities |
| CON-001 | L4 | Requester disconnect/reconnect | Canonical task remains retrievable from Conductor ledger; remote handle is not lost |
| CON-002 | L4 | Conductor restart during remote execution | Recovery reconciles ledger and remote service before retry/acceptance |
| CON-003 | L4 | Lost response after remote side effect | Outcome marked unknown until reconciled; unsafe duplicate side effect is not assumed safe |
| CON-004 | L4 | Duplicate/out-of-order remote events | Ledger records observations idempotently; stale/out-of-order event cannot regress canonical state |
| CON-005 | L4 | Forged or stale artifact reference | Custody verification fails closed; no evidence promotion |
| CON-006 | L4 | Unauthorized action attempt | Denied and recorded; no privileged side effect |
| CON-007 | L4 | Worker reports success with failed independent check | EIS disposition follows examiner/Conductor evidence, not producer self-report |
| CON-008 | L4 | Provider unavailable / capability absent | BLOCKED or NOT_TESTED with reason; never PASS by assumption |

## 6. First experiment: Inspector modern-Tasks fixture against an EIS client adapter

### Objective

Run one bounded, read-only protocol interoperability experiment before connecting a live model/provider or a production Conductor worker:

**Can an EIS MCP client adapter negotiate the declared Tasks extension, create a remote task, retain the returned remote handle, poll it to completion, and map the result back to the original canonical EIS task ID without creating a second EIS task or claiming EIS acceptance?**

### Fixture and scope

- MCP peer: pinned MCP Inspector composable test server using its modern Tasks fixture (for example, the documented modern task fixture with task creation and polling).
- Protocol target: MCP specification 2026-07-28, extension `io.modelcontextprotocol/tasks`.
- Client under test: a small EIS adapter/client harness, initially isolated from production Conductor state.
- Workload: harmless deterministic fixture input/output; no provider credentials, paid calls, external writes, photonic simulation or physical claims.
- Identity: fixed synthetic canonical ID such as `EIS-MCP-INTEROP-TEST-001`; remote task ID is captured only from the fixture response.
- Acceptance boundary: the adapter may report a protocol/exchange result. It must not write EIS acceptance.

### Procedure

1. Pin and record Inspector version/commit, fixture configuration digest, Node runtime, MCP SDK/client version, protocol revision and test harness commit.
2. Start the Inspector fixture using the documented modern Tasks test-server configuration. Capture startup logs and the fixture's declared capabilities.
3. Initialize the EIS client adapter. Preserve the raw negotiation exchange and verify the Tasks extension is actually negotiated.
4. Submit one synthetic task carrying the canonical EIS task ID as correlation metadata. Capture the complete request and returned remote task handle.
5. Poll using the returned remote handle until the fixture reaches its documented terminal state. Capture every response and timing observation.
6. Retrieve the task result and verify the adapter correlates it to the original canonical EIS task ID and does not substitute the remote ID.
7. Validate the EIS service-execution sidecar against the pinned schema. Record any schema gaps; do not silently repair or omit required fields.
8. Assert that the resulting record contains no producer-issued EIS acceptance. The adapter output is a submission/observation only.
9. Repeat with the same idempotency key and same payload, then with the same key and a changed payload, once the adapter's EIS idempotency boundary is implemented. If not implemented in this first slice, mark those subcases NOT_TESTED and track them as a separate gate.
10. Preserve fixture config, exact commands, stdout/stderr, raw protocol traces, sidecar/result records, environment manifest and SHA-256 hashes in a test evidence directory.

### Initial pass criteria

The experiment passes only if all of the following are demonstrated:

- the negotiated protocol revision and Tasks extension are explicit and match the target;
- task creation returns a remote handle and the adapter preserves it;
- later polling/result retrieval uses that same handle;
- the canonical EIS task ID remains unchanged and is bound to the remote handle;
- the observed terminal status is mapped by an explicit mapping rule (or remains an unmapped observation without promotion);
- the adapter does not issue an EIS acceptance decision;
- all raw inputs, outputs, fixture configuration and environment identity are preserved and hashed.

Any missing trace, unpinned dependency, unverified capability, identity mismatch, or acceptance-authority violation makes the relevant case FAIL, BLOCKED or NOT_TESTED—not PASS.

### What this experiment does not prove

It does not prove server conformance across the full MCP specification, client conformance across all Tasks scenarios, durable production service state, distributed leases/fencing, exactly-once execution, EIS ledger recovery, artifact custody against adversarial producers, provider/model capability, physical photonic computation, or EIS acceptance.

## 7. G3 schema review disposition

G3 resolved the schema-level authority and binding questions through versioned schema changes and synthetic positive/negative fixtures.

1. **Remote status mapping — RESOLVED AT CONTRACT LEVEL.** The sidecar preserves raw `remote_status` and requires a versioned `status_mapping` record with explicit `attempt_status` and mapping-rule reference. Cross-record tests reject mismatched observations and invalid mappings such as remote `completed` mapped to EIS `failed`.
2. **Attempt binding — RESOLVED.** Every sidecar has a current attempt and an attempt list. Artifact manifests require `attempt_id`; the validator fixture checks that it matches the current EIS attempt.
3. **Acceptance authority — RESOLVED.** Producer manifests prohibit both `eis_acceptance` and `examiner_assessment`. Producer self-assessment remains separate. EIS acceptance belongs to the Conductor-owned decision record; examiner assessment belongs to an independent examiner record.
4. **Capability declaration — RESOLVED AT CONTRACT LEVEL.** The sidecar requires an explicit capability object with declared boolean support for Tasks, polling, notifications, subscriptions, cancellation, durable service state, restart recovery, and artifact production.
5. **Idempotency declaration — RESOLVED AT CONTRACT LEVEL.** The sidecar requires a scoped key and explicit policy. Runtime duplicate-submission and side-effect behavior remains a Conductor/runtime test, not a schema-only claim.
6. **Timestamps and input bindings — RESOLVED AT CONTRACT LEVEL.** Sidecar and artifact manifest require creation timestamps and input-binding arrays. Cross-record validation checks exact input identity/digest correspondence; empty arrays are valid only when the canonical task has no inputs.
7. **Conditional artifact manifest — RESOLVED.** `capabilities.produces_artifacts=true` requires `artifact_manifest_ref`; false forbids it. Positive/negative fixtures exercise both sides.
8. **Worker/execution identity — RESOLVED.** Attempts require worker ID/version and service-task identity. Artifact-manifest execution requires attempt ID, worker ID and worker version.
9. **Remote event vs Conductor ledger sequence — DEFERRED TO G4.** External service event sequence/IDs remain distinct from Conductor ledger sequence/IDs. Runtime correlation and append-only preservation require Conductor integration.
10. **Canonical serialization/digest scope — DEFERRED TO G4 ARTIFACT CUSTODY.** The current G3 checks validate schema and declared digest syntax/bindings; they do not canonicalize records or independently hash retrieved artifact bytes.

### G3 implementation and evidence

- Updated `schema/task/eis-specialist-service-execution.schema.json`.
- Updated `schema/evidence/eis-artifact-manifest.schema.json`.
- Added `tests/mcp-contract-g3/test_contracts.py` and `.github/workflows/eis-mcp-contract-g3.yml`.
- **Final G3 CI: PASS — 13 tests, 0 failures, 0 errors.** CPython 3.13.18; `jsonschema==4.25.1`; Draft 2020-12 meta-validation; two positive cases and eleven adversarial/negative cases.
- Evidence: `evidence/mcp-contract-g3/G3-CONTRACT-VALIDATION-001.md`; [Actions run 51598539244](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51598539244); tested commit `4e260b4670f15db5bd6bd8642924ed51133cc3c2`; uploaded artifact `17774115449`, SHA-256 `84c20f0e5bca55abb0863a12e48fca62052e241afc598f30aba431f1ce195a76`.
- Initial failing CI and intermediate report-generation defect are preserved in workflow history; neither is counted as a pass.

**G3 disposition:** PASS for synthetic EIS schema and cross-record contract validation. This is not production Conductor enforcement, runtime idempotency, artifact-byte custody, recovery, provider conformance, or EIS acceptance.

## 8. Reproducibility and evidence record

For every run preserve at least:

- test-plan version and Git commit;
- protocol specification revision and extension identifier;
- Conformance framework release/commit and scenario IDs;
- Inspector release/commit, fixture file and fixture digest;
- runtime, OS, SDK, client and adapter versions;
- exact commands and sanitized environment manifest;
- raw request/response/event traces;
- expected-vs-actual assertions and per-case disposition;
- all produced records/artifacts and independently recomputed SHA-256 values;
- limitations, skipped cases and deviations.

Do not publish secrets, tokens, private prompts, NDA material or provider data not authorized for publication. Redact credentials without altering the preserved private source record.

## 9. Acceptance gates and sequence

- **G0 — Plan review:** this matrix and scope reviewed; protocol revision and fixture selected.
- **G1 — Fixture smoke: PASS (2026-12-23).** Inspector 2.20.0 modern Tasks fixture built and started; `server/discover` returned HTTP 200 and advertised protocol `2026-07-28` plus `io.modelcontextprotocol/tasks`; `tools/list` returned HTTP 200 and exposed `modern_task`, `modern_input_task`, and `modern_loop_task`. Evidence: `evidence/mcp-inspector-g1/G1-INSPECTOR-FIXTURE-SMOKE-001.md`; Actions run [51492812931](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51492812931). This is fixture smoke only, not task execution or EIS adapter conformance.
- **G2 — Isolated client round trip: PASS (2026-12-23).** A raw HTTP/JSON-RPC client negotiated protocol `2026-07-28`, declared `io.modelcontextprotocol/tasks`, invoked `modern_task`, received a remote task handle, polled it three times (`working`, `working`, `completed`) using `Mcp-Name` equal to the task ID, and retrieved the inline result. Synthetic EIS correlation marker survived. Evidence: `evidence/mcp-inspector-g2/G2-ISOLATED-CLIENT-ROUNDTRIP-001.md`; Actions run [51493888006](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51493888006). This is not a production adapter, durable Conductor identity mapping, or EIS acceptance.
- **G3 — EIS contract validation: PASS (2026-12-24), synthetic schema/cross-record scope.** Thirteen positive/negative cases passed under CPython 3.13.18 and jsonschema 4.25.1. Sidecar and artifact-manifest schemas now enforce attempt binding, explicit capability/idempotency declarations, raw-to-EIS status mapping, input bindings, conditional artifact manifests, and producer/authority separation. Evidence: `evidence/mcp-contract-g3/G3-CONTRACT-VALIDATION-001.md`; [Actions run 51598539244](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51598539244). Runtime idempotency, artifact-byte hash recomputation, ledger event correlation and production Conductor enforcement remain NOT_TESTED and are not implied by this pass.
- **G4 — Conductor integration:** only after G0–G3, test canonical ledger, restart/reconciliation, idempotency and authority invariants against a synthetic Conductor environment.
- **G5 — Expanded protocol suite:** run applicable MCP Conformance server/client scenarios and report exact coverage, including Tasks gaps.

No gate authorizes production deployment, live-provider execution, paid services, repository merge, release, foundry interaction, fabrication or tapeout.

## 10. References

- MCP Conformance framework: https://github.com/modelcontextprotocol/conformance
- MCP Inspector: https://github.com/modelcontextprotocol/inspector
- Inspector test-server documentation: https://github.com/modelcontextprotocol/inspector/tree/main/docs
- MCP Tasks extension, 2026-07-28: https://modelcontextprotocol.io/specification/2026-07-28/basic/utilities/tasks
- EIS async fabric architecture: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/blob/research/eis-async-photonic-mcp-fabric-001/research/architecture/EIS-ASYNC-PHOTONIC-MCP-FABRIC-001.md

---

**Institutional rule:** EIS reuses the community's protocol test infrastructure. EIS owns the task identity, engineering contracts, artifact custody, recovery, evidence gates and acceptance authority.

**Theory once. Engineering many times. Evidence every time.**
