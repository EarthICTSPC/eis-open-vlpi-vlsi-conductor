# EIS-G52-LIVE-MCP-TRANSPORT-FAULT-INJECTION-001 — CI Evidence

**Gate disposition:** PASS — live synthetic MCP transport fault injection; client-journal recovery only.  
**PR:** https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/166  
**Tested commit:** `7f849c85c859a1f5ad65ca9f604117cf44be8c38`  
**Workflow run:** [51614953479](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51614953479)  
**Job:** `159536258010` — `live-transport-fault-injection` — success  
**Artifact ID:** `17779194166`  
**Artifact ZIP SHA-256:** `36efa12982cb112d48549f1e3c316cf82e2b9419223cf3755a0ae7e2f4727f81`

The artifact was downloaded, unpacked and inspected. Its ZIP SHA-256 was recomputed and matched the GitHub artifact digest.

## Environment and pinned inputs

- MCP Inspector commit: `635d44578c626287ecc31344199f28aaa1372c36`
- Node: `v24.22.1`
- npm: `11.19.1`
- Python: `3.13.18`
- `jsonschema==4.25.1`

## Results

### Lost create response

- Proxy forwarded one `tools/call` to the Inspector fixture.
- Fixture returned HTTP 200 and a remote task ID; proxy recorded that ID in its evidence log, then destroyed the downstream response.
- Client had persisted `CREATE_INTENT` before sending the call.
- Client persisted `AMBIGUOUS_CREATE` after the transport error.
- Restart returned `INCONCLUSIVE`; automatic retry was false.
- Exactly one `tools/call` was forwarded. The remote ID was not delivered to the client.

### Lost polling response

- Client received and durably journaled remote task ID `e0da221c-b67e-4cf5-811a-a7a65f44efab`.
- Proxy dropped the first `tasks/get` response after upstream HTTP 200.
- First client process persisted `POLL_INTERRUPTED`.
- Restart resumed polling the exact same remote task ID.
- One `tools/call` and three `tasks/get` requests were forwarded; final state was `COMPLETE`.

### Regression

G4 regression report: 44 tests, 0 failures, 0 errors.

## Input hashes

Client and proxy:
- `tests/mcp-conductor-g52/client.mjs`: `752636cd7073ea8a6c9d53e98af25395b512691dd8800c3e233a9c6077a2e5ec`
- `tests/mcp-conductor-g52/fault-proxy.mjs`: `34ac1affc5456b5ef0b4a54059dd31ca74aa41d6e71326c7b0be29c913cb99de`
- `tests/mcp-conductor-g52/scenario.mjs`: `54c5e813ec02c48eea09bf12cceb266f8fc6f2f33639ccaea71ad11534cf3772`

Conductor regression inputs:
- `conductor_wood/recovery.py`: `54b110f740272f19265df5d02956be143c21db059a45077d442e6b769e6051e3`
- `conductor_wood/specialist_binding.py`: `6871261998ff8e5a2801954eeaed83acb6d9b787a22d341e84f4bf2948b09dc5`
- `conductor_wood/ledger.py`: `559e0c48675935a659e0ca0fc257bfcf5b310cdd634c933428a7e20d8390eefc`

## Important boundary

This gate tests actual MCP Streamable HTTP requests through a response-dropping proxy, but the durable journal is held by the test client. The test does **not** yet wire these live transport events into the G5.1 `WoodLedger` recovery primitives. The 44-test G4 run is an independent regression, not proof of a live MCP-to-WoodLedger recovery transaction.

The Inspector fixture is synthetic. The create-loss case intentionally remains INCONCLUSIVE because no universal provider-side lookup-by-idempotency-key guarantee is assumed. No exactly-once execution, provider idempotency, distributed lease/fencing, production-provider behavior, signed receipts, external anchoring, EIS acceptance, HOTL approval or production readiness is claimed.
