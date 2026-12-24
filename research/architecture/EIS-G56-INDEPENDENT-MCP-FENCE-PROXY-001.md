# EIS-G56-INDEPENDENT-MCP-FENCE-PROXY-001

Status: draft evidence gate. EIS acceptance: NOT_ISSUED.

## Objective

Test the EIS fencing contract against a separately hosted specialist MCP service. The EIS-authored proxy is the enforcement boundary for providers that do not implement the EIS fence extension.

G5.4 proves local lease/fencing logic in isolation. G5.5 proves that fencing can be integrated with an EIS synthetic MCP receiver. G5.6 tests whether a WoodLedger-backed EIS proxy rejects stale calls before they reach an independently operated specialist service.

## Peer selection

AWS Knowledge MCP is selected as a read-only external specialist service:
- Endpoint: https://knowledge-mcp.global.api.aws
- Vendor documentation: https://awslabs.github.io/mcp/servers/aws-knowledge-mcp-server
- Public documentation says it supports Streamable HTTP, exposes AWS documentation search/read tools, requires no authentication, and is subject to rate limits.
- The test invokes only `aws___search_documentation`; no AWS account, cloud resource, or mutating API is used.

The peer is independently hosted by AWS. EIS does not control its implementation or claim that it understands EIS fencing metadata.

## Enforcement architecture

```text
Conductor worker A/B
    |
    | MCP tools/call + params._meta["com.earthictspc/eisFence"]
    v
EIS fence proxy
    |  parse and require task/attempt/worker/token/epoch/idempotency key
    |  delay injection before admission
    |  SQLite BEGIN IMMEDIATE
    |  compare owner + fencing token + expiry in WoodLedger DB
    |  hold the SQLite write lock through upstream HTTP response
    v
AWS Knowledge MCP service
```

The EIS proxy is permanent for untrusted providers unless a provider-native enforcement contract is independently adopted and tested. Provider-native fencing is optional cooperation, not assumed behavior. A provider that does not understand EIS metadata must still sit behind the EIS enforcement boundary.

## Request metadata

Every fenced `tools/call` carries a namespaced extension in JSON-RPC `params._meta`:

- `taskId`
- `attemptId`
- `workerId`
- `token`
- `epoch`
- `idempotencyKey`

The test binds `epoch == token`; the durable per-task token counter must increase on takeover. Missing or malformed fence metadata fails closed. A valid idempotency key does not override a stale token: fence validation occurs before any upstream forwarding.

This is an EIS extension, not a claim of MCP-standard fencing. MCP's `_meta` is a metadata extension point; ordinary servers are not expected to enforce EIS-specific keys.

## Adversarial scenario

1. Two independent Node processes negotiate directly with the separately hosted AWS Knowledge MCP service through the EIS proxy.
2. Worker A acquires token 1 with a short lease and submits a read-only documentation-search call.
3. The proxy deliberately holds A's request before its authorization transaction and records that arrival.
4. A's lease expires. Worker B acquires token 2 and sends the same specialist tool call.
5. The proxy checks token 2 against the current SQLite lease and forwards exactly one call to AWS.
6. The delayed A request reaches the authorization point after takeover. The proxy rejects token 1 before forwarding it.
7. A third call omitting the fence metadata is also rejected before upstream forwarding.
8. The test verifies one authorized/forwarded call, two rejections, monotonic token epoch, and the WoodLedger hash chain.

The proxy holds the SQLite write lock across forwarding and response receipt. Lease takeover uses the same database lock. This serializes admission and lease takeover on one host: a new lease cannot become current while a previously admitted HTTP call is still in the proxy's forwarding transaction.

## Explicit limitations

- AWS Knowledge MCP is a read-only specialist service; this test does not prove a remote write side effect was prevented.
- The selected AWS endpoint is not being claimed to support MCP Tasks. Task recovery, `tasks/cancel`, stale cancellation, and terminal-state races are NOT_TESTED.
- Provider-side EIS fencing is NOT_TESTED and is not expected. The proxy is the authority.
- Single-host SQLite only. No multi-host proxy consensus, distributed lock service, clock-skew envelope, or network-partition proof.
- The proxy cannot retract work already accepted by a provider. Holding the lock through the HTTP response bounds the admission race, but work that continues asynchronously after the provider responds is outside this proof.
- Idempotency is carried and bound in the EIS fence metadata, but provider-side idempotency enforcement is UNKNOWN.
- No exactly-once guarantee, signed/external ledger anchor, production authorization, or EIS acceptance.

## Acceptance criteria

- Separate AWS-hosted MCP endpoint successfully negotiates and lists tools.
- A valid token-2 call reaches the provider and returns a read-only result.
- Delayed token-1 call is rejected by EIS proxy after token-2 takeover and is not forwarded.
- Missing fence metadata is rejected and not forwarded.
- Epoch is monotonic and bound to the fencing token.
- One upstream tool call, two proxy rejections.
- WoodLedger hash chain verifies.
- G5.4 and G4 regressions pass.
- EIS acceptance remains NOT_ISSUED.
