# EIS-G56-EXTERNAL-MCP-FENCE-PROXY-001

Status: draft integration gate. EIS acceptance: NOT_ISSUED.

## Objective

Verify that Conductor fencing is enforced by a permanent EIS-controlled proxy before an MCP request reaches an independently operated specialist service. MCP itself does not standardize an EIS fencing token. The carrier is the MCP request metadata extension `params._meta`; the enforcement authority is EIS, not the peer provider.

## Peer selection

SondaHub's public MCP test endpoint (`https://api.sondahub.com/mcp`) is a separately operated Streamable HTTP MCP service. Its published documentation describes no-auth test access and simulated write tools. The test uses `fleet_send_command(action=identify)`, explicitly documented as simulated. This avoids modifying a real customer system. The peer is independent; the test action is sandboxed/simulated.

## Enforcement topology

```
Conductor worker
   |
   | tools/call + params._meta{eis.fence.*}
   v
EIS fence-enforcing proxy  ---- SQLite/WoodLedger
   |  validate task, attempt, owner, token/epoch, expiry,
   |  terminal state, idempotency key
   |  hold DB write lock across upstream request
   v
Independent SondaHub MCP peer
```

The proxy is the permanent enforcement boundary for untrusted providers. Provider-native EIS fencing is optional and may be recorded only after independent verification. A provider that ignores `eis.fence.*` is not considered fence-capable.

## Required adversarial sequence

1. Worker A acquires token/epoch 1 and sends a simulated write through a delay relay.
2. Relay holds A's request before the EIS proxy.
3. Worker B acquires token/epoch 2 after A's lease expires.
4. B sends a valid `fleet_send_command(action=identify)` through the EIS proxy; proxy validates the request metadata and forwards it to SondaHub.
5. Conductor records terminal state.
6. EIS proxy is restarted.
7. Delayed A request is released and reaches the restarted proxy with the same idempotency key as B's request.
8. Proxy must reject A for stale fence, terminal task state and duplicate idempotency key, without forwarding to SondaHub.
9. Evidence verifies one forwarded write, zero stale forwarded writes, durable terminal state and valid WoodLedger chain.

## Metadata contract

Every `tools/call` must include all fields in `params._meta`:
- `eis.fence.token` integer
- `eis.fence.epoch` integer, equal to the monotonic fencing token
- `eis.task.id`
- `eis.attempt.id`
- `eis.worker.id`
- `eis.idempotency.key`
- `eis.now.ms` integer logical timestamp

Missing metadata is fail-closed. Idempotency cannot override a stale fence or terminal task state.

## Registry discipline

The registry snapshot distinguishes listing from test verification. Required fields include MCP layer, transport, Tasks support, recovery owner, idempotency enforcement, fence support, snapshot date, verification status/artifact and authority. Authority is the literal constant `never` for every model/service.

## Acceptance criteria

- Actual Streamable HTTP initialize, tools/list and tools/call against independent provider endpoint.
- EIS proxy forwards valid current-fence call and preserves provider response.
- Delayed stale request carries explicit _meta fence metadata and is rejected before upstream forwarding.
- Rejection includes stale fence, terminal state and duplicate idempotency reasons.
- EIS proxy restarts between accepted request and stale request delivery; durable state survives.
- Exactly one simulated write call is forwarded; zero stale calls forwarded.
- G5.5, G5.4 and G4 regression workflows pass.
- Evidence artifact includes registry snapshot verification row, proxy/relay logs, worker outputs, SQLite DB and chain result.
- EIS acceptance remains NOT_ISSUED.

## Nonclaims

This does not prove provider-native fencing, provider-side idempotency, real-world device command execution, exactly-once execution after an ambiguous upstream response, multi-host proxy consensus, distributed clock correctness or production readiness. The external peer's writes are documented simulations. The proxy is the EIS enforcement point; the peer is not assumed to enforce EIS metadata.
