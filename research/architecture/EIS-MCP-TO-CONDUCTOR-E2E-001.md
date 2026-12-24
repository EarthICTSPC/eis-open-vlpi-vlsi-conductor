# EIS-MCP-TO-CONDUCTOR-E2E-001 — G5

**Gate:** G5 — end-to-end MCP-to-Conductor synthetic integration  
**Status:** PASS — synthetic MCP Tasks transport-to-Conductor integration; see the G5 CI evidence record  
**Base:** `research/eis-g4-specialist-conductor-integration-001`  
**Scope:** Public synthetic tasks and the pinned MCP Inspector modern-Tasks fixture only.

## Objective

Connect the previously isolated G2 raw MCP Tasks client to the G4 specialist binding adapter. Prove that the remote MCP task handle is correlated with one canonical EIS task and attempt, that the returned artifact bytes are independently checked, and that Conductor retains a replayable local ledger record.

## Execution path

1. Conductor creates a canonical public-only task snapshot containing the specialist task contract.
2. The Node client negotiates MCP protocol `2026-07-28`, declares `io.modelcontextprotocol/tasks`, and discovers the fixture's extension.
3. The client invokes `modern_task`, captures the distinct remote task ID, and polls `tasks/get` using that same ID and the required `Mcp-Name` routing header.
4. The client verifies the terminal result contains the canonical EIS correlation marker and exports a local receipt plus synthetic artifact bytes.
5. The Python integration runner constructs the G3 sidecar and artifact manifest from the receipt, then calls the existing G4 `bind_specialist_result` adapter.
6. G4 validates canonical task snapshot, EIS/service/attempt/worker identity, status mapping, input bindings, schemas, scoped idempotency, artifact digest and byte size, then appends the validation/custody events.
7. The runner resubmits the identical receipt after the Conductor ledger append (a Conductor-caller retry boundary), closes/reopens SQLite, replays the task, and verifies the hash chain and absence of duplicate submission receipts.

## Acceptance criteria

- MCP fixture advertises the modern Tasks extension.
- Remote task ID is distinct from canonical EIS task ID and remains constant across polling.
- Every `tasks/get` call carries `Mcp-Name` equal to the remote task ID.
- Remote task reaches `completed`; returned result contains the EIS correlation marker.
- Conductor binding references the exact canonical EIS task, remote service task and attempt.
- G4 independently hashes the returned artifact bytes and verifies declared size.
- The result is `VALIDATED_FOR_EXAMINATION`, never EIS accepted.
- Repeating the same submission after the first Conductor ledger append is idempotent and does not duplicate `SPECIALIST_SUBMISSION_RECEIVED`.
- SQLite restart/replay succeeds and the ledger hash chain verifies.

## Evidence

The final corrected PR workflow run [51603486942](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51603486942) passed. It preserves the full MCP request/response trace, exported receipt, G4 test report, G5 result report, pinned toolchain versions and source/schema SHA-256 values. The uploaded artifact (ID `17775121864`) has SHA-256 `c3dcbfb07bcc7c786fb600ea935002c2f83ed3a380cacaca68d94677f2c00971`; it was downloaded and inspected. The corrected sidecar does not fabricate remote event IDs; observed polls remain in the receipt. The retry is explicitly scoped to a repeated Conductor receipt after append, not a lost response after remote MCP task creation. See `evidence/mcp-conductor-g5/G5-MCP-TO-CONDUCTOR-E2E-001.md`.

## Explicit nonclaims

This gate does not test an external provider, a production MCP server, remote artifact URI retrieval/streaming, duplicate remote `tools/call` delivery, a lost response immediately after remote task creation, a crash between remote task creation and Conductor binding, remote task restart recovery, or an end-to-end corrupted-artifact injection (G4 tests artifact mismatch separately). It also does not test distributed leases or fencing, cancellation, push notifications, production multi-process concurrency, signed evidence, external ledger anchoring, EIS acceptance, HOTL approval or release. The receipt-to-adapter handoff is a local file boundary within one CI job. The Inspector fixture's service capabilities must not be represented as production guarantees.

**G5 PASS**, if achieved, means only that the synthetic MCP Tasks transport and G4 Conductor binding work together end-to-end under the tested conditions.
