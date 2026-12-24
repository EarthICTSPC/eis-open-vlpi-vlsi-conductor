# EIS-G52-LIVE-MCP-TRANSPORT-FAULT-INJECTION-001

**Gate:** G5.2 — live MCP transport fault injection  
**Status:** PASS — live synthetic transport fault injection; client-journal recovery only.  
**Base:** G5.1 branch `research/eis-g51-adversarial-recovery-custody-001`  
**Scope:** Pinned MCP Inspector modern-Tasks fixture, live Streamable HTTP transport, deterministic response-dropping proxy, durable client journal.

## Objective

Exercise the failure windows that G5 and G5.1 did not cover: the remote server executes a request but the HTTP response is lost before the client receives it. The proxy sits between the MCP client and the pinned Inspector fixture and drops selected upstream responses after the fixture has processed the request.

## Scenarios and observed result

1. **Lost create response — PASS / INCONCLUSIVE by design.** The client writes `CREATE_INTENT` before `tools/call`. The proxy forwards the call, receives the upstream HTTP 200 response containing a remote task ID, records that ID in its evidence log, and destroys the downstream connection. The client persists `AMBIGUOUS_CREATE`. A restarted client returns `INCONCLUSIVE`, does not retry `tools/call`, and does not claim it knows the remote ID. Exactly one create request was forwarded.
2. **Lost poll response — PASS.** The client receives and durably records the remote task ID, then the proxy drops the first `tasks/get` response after upstream HTTP 200. The first process records `POLL_INTERRUPTED`. A restarted process reads the journal and resumes `tasks/get` against the same remote ID. One create and three poll requests were observed; the task reached `COMPLETE`.

## Evidence

- Workflow run [51614953479](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51614953479), job `159536258010`: success.
- Tested commit: `7f849c85c859a1f5ad65ca9f604117cf44be8c38`.
- Artifact ID: `17779194166`; ZIP SHA-256: `36efa12982cb112d48549f1e3c316cf82e2b9419223cf3755a0ae7e2f4727f81`.
- Artifact downloaded, unpacked and inspected; ZIP digest independently recomputed and matched.
- G4 regression: 44 tests, 0 failures, 0 errors.
- Pinned Inspector commit: `635d44578c626287ecc31344199f28aaa1372c36`; Node `v24.22.1`; Python `3.13.18`; `jsonschema==4.25.1`.
- Full machine-readable results, journals, proxy logs, environment and source hashes are preserved in the artifact and in `evidence/mcp-conductor-g52/G52-LIVE-MCP-TRANSPORT-FAULT-INJECTION-001.md`.

## Important boundary

This gate tests actual MCP Streamable HTTP requests through a response-dropping proxy, but the durable journal is held by the test client. It does **not** yet wire live transport events into the G5.1 `WoodLedger` recovery primitives. The 44-test G4 run is an independent regression, not proof of a live MCP-to-WoodLedger recovery transaction.

The Inspector fixture is synthetic. The create-loss case intentionally remains INCONCLUSIVE because no universal provider-side lookup-by-idempotency-key guarantee is assumed. This gate does not establish exactly-once execution, provider idempotency, distributed leases/fencing, multi-region durability, remote artifact URI retrieval, signed receipts, external anchoring, EIS acceptance, HOTL approval or production readiness.
