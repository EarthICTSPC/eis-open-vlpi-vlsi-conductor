# EIS-G52-LIVE-MCP-TRANSPORT-FAULT-INJECTION-001

**Gate:** G5.2 — live MCP transport fault injection  
**Status:** Implementation / CI evidence pending  
**Base:** G5.1 branch `research/eis-g51-adversarial-recovery-custody-001`  
**Scope:** Pinned MCP Inspector modern-Tasks fixture, live Streamable HTTP transport, deterministic response-dropping proxy, durable client journal.

## Objective

Exercise the failure windows that G5 and G5.1 did not cover: the remote server executes a request but the HTTP response is lost before the client receives it. The proxy sits between the MCP client and the pinned Inspector fixture and drops selected upstream responses after the fixture has processed the request.

## Scenarios

1. **Lost create response.** The client writes `CREATE_INTENT` before `tools/call`. The proxy forwards the call, receives the upstream response, records that the fixture returned a remote task ID, and destroys the downstream connection. The client must persist `AMBIGUOUS_CREATE`. A restarted client must return `INCONCLUSIVE`, must not retry `tools/call`, and must not claim it knows the remote ID.
2. **Lost poll response.** The client receives and durably records the remote task ID, then the proxy drops the first `tasks/get` response. The first process records `POLL_INTERRUPTED`. A restarted process reads the journal and resumes `tasks/get` against the same remote ID. Exactly one `tools/call` is permitted in this scenario.

## Acceptance criteria

- Pinned Inspector commit and Node runtime are verified in CI.
- Fault proxy confirms upstream processing before dropping the selected response.
- Lost-create case ends INCONCLUSIVE with one create request and no automatic retry after restart.
- Lost-poll case resumes with the exact journaled remote task ID and no replacement create.
- Machine-readable results, client journals, proxy logs, environment and source hashes are preserved as CI artifacts.
- Existing G4 regression suite remains green.
- EIS acceptance remains NOT_ISSUED.

## Explicit nonclaims

This is still a synthetic Inspector fixture, not a production provider. The lost-create case intentionally remains INCONCLUSIVE because MCP Tasks does not itself give Conductor a universal provider-side lookup-by-idempotency-key guarantee. The test does not establish exactly-once execution, provider idempotency, distributed leases/fencing, multi-region durability, remote artifact URI retrieval, signed receipts, external anchoring, EIS acceptance, HOTL approval or production readiness.
