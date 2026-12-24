# EIS-G58-INDEPENDENT-MCP-WRITE-FENCING-001

Status: implementation under test. EIS acceptance: NOT_ISSUED.

## Objective

Exercise the EIS WoodLedger-backed fence proxy against an independently operated, remotely hosted MCP service whose mock REST backend persists writes. Unlike G5.7, the peer is not an EIS-authored process and does not share the CI host or database.

## Selected peer

- Provider/service: Mockbird hosted mock REST/MCP service.
- MCP endpoint: `https://mockbird.mockbird.workers.dev/mcp`.
- Transport: Streamable HTTP.
- Protocol target: `2025-06-18`.
- Tool surface: `create_project`, `add_resource`, `write_record`, `query_records`, `inspect_requests`, `delete_project`.
- A per-run isolated project is created with a 3,600-second TTL and explicitly deleted after verification. The project admin key remains process memory only and is excluded from logs and artifacts.
- The service is a hosted mock REST API with persistent project-scoped data, not a production specialist domain API. This is an external write-boundary test, not evidence of production provider maturity.

## Topology

1. Conductor lease state and append-only WoodLedger in CI SQLite.
2. EIS G5.8 proxy on loopback, using the G5.4 lease/fencing transaction primitive.
3. Independently operated Mockbird MCP endpoint over HTTPS.
4. Mockbird's own project database and request inspector, separate from EIS's ledger.

## Adversarial sequence

1. Bootstrap worker acquires token 1 and creates an isolated Mockbird project, a zero-seed resource, and one seed record.
2. Bootstrap worker releases its lease.
3. Worker A acquires token 2 with a short lease and dispatches two writes through the EIS proxy: a PATCH attempting to overwrite the seed record and a POST attempting to create a second record. The proxy holds both before authorization.
4. Token 2 expires. Worker B acquires token 3.
5. Worker B performs an authorized PATCH to set the seed record value to `AUTHORIZED`.
6. Delayed Worker A PATCH and POST resume and must receive HTTP 403 / `STALE_OR_EXPIRED_FENCING_TOKEN`; neither is forwarded.
7. Read the independent provider's persisted collection. Exactly one record must remain, and the seed record must contain `AUTHORIZED`; neither stale marker may exist.
8. Query the provider's own request inspector and confirm it contains no stale mutation payloads.
9. Delete the seed record and verify its absence. Delete the per-run project. A 3,600-second provider TTL is a crash-recovery cleanup fallback.
10. Verify WoodLedger event chain, payload hashes, and SQLite integrity. Preserve hashes and sanitized provider responses.

## Acceptance criteria

- MCP initialize and tools/list succeed through the proxy with the pinned protocol version.
- Project is a unique per-run fork or blank project with TTL; no secrets enter artifacts.
- Provider confirms a persistent seed record.
- Both stale token-2 writes reach the proxy hold point.
- Worker B obtains token 3 and performs an authorized remote PATCH.
- Stale Worker A PATCH and POST are rejected before upstream forwarding with a non-retryable stale-fence reason.
- Provider readback shows one record with the authorized value and no stale-create marker.
- Provider request inspector shows no stale mutation payload.
- Authorized cleanup deletes the test record and confirms absence; project deletion succeeds.
- WoodLedger chain and G5.4/G4 regressions pass.

## Evidence classification

- `SOURCE_REPORTED`: provider tool schemas and public service behavior described by provider/registry documentation.
- `PROXY_OBSERVED`: requests admitted, forwarded, or rejected by EIS proxy.
- `PROVIDER_REPORTED`: remote query/readback and provider request inspector output.
- `DERIVED`: response digests and WoodLedger hash-chain recomputation.
- EIS acceptance remains `NOT_ISSUED`.

## Explicit nonclaims

- Mockbird is a hosted mock REST/MCP service, not a production specialist domain API.
- Provider-native EIS fencing is not implemented; EIS proxy is the enforcement boundary.
- Single-host CI and SQLite; no multi-host proxy coordination or distributed consensus.
- No exactly-once guarantee beyond the observed remote state and provider request inspector.
- No MCP Tasks, cancellation, terminal-state, network-partition, or proxy-restart race tested.
- Provider request inspector is provider-reported evidence, not independently attested server telemetry.

## Execution status — BLOCKED

First CI attempt: workflow run #1, tested commit `a17ce0b60e5b6bba4362dc0a07a08d3b22a77b58`.

The external Mockbird endpoint returned Cloudflare HTTP 403 error 1010 (`browser_signature_banned`) on MCP initialize. The response explicitly instructed clients not to retry. EIS will respect the peer's access restriction; no User-Agent spoofing, proxy rotation, or bypass attempt will be made.

No remote project, resource, or record was created. The race did not execute. G5.4 and G4 steps were skipped because the first test step failed.

This is an external peer access/policy block, not a fencing pass or a demonstrated fencing defect. The harness remains unvalidated against this peer.

Other candidate notes:
- ReqRes has persistent CRUD and auto-expiring projects, but its terms require organisations using the service for commercial development/testing (including shared CI) to use a paid plan or team/company licence. Do not use the free tier for EIS CI without permission/licensing.
- SondaHub public write tools are explicitly simulated and carry changes in a client session token; they do not satisfy the persistent remote-side-effect criterion.
- MockAPI offers stateful CRUD over MCP but requires an API key or user OAuth. No credential is available in this workflow.

Next action is to obtain provider-approved access to a write-capable independent MCP peer or an EIS-authorized credential for a suitable service. EIS acceptance remains `NOT_ISSUED`.
