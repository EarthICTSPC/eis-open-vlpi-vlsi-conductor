# EIS-LEAN-LSP-MCP-SINGLE-SERVER-CONCURRENCY-001

Status: experimental; no qualification claim.

## Question

Can one `lean-lsp-mcp` stdio server process accept two concurrent diagnostic tool calls through one initialized MCP client session and execute both diagnostics concurrently against its shared Lean server?

This follows the passing two-server experiment `EIS-LEAN-LSP-MCP-CONCURRENCY-001`. It is isolated on its own branch and does not alter that baseline, Physlib, Kimina, or any formal contract.

## Pinned inputs

- Lean: `v4.36.0`
- Python: `3.11`
- `lean-lsp-mcp`: source commit `7932203d79db213852db215835bd79c943bb99b0` (0.33.0)
- `leanclient`: `0.13.2`
- MCP Python SDK: `2.2.0`
- Transport: stdio
- MCP server processes: exactly one
- MCP client sessions: exactly one
- Concurrent calls: two `lean_diagnostic_messages` requests against the existing Good.lean and GoodTwo.lean fixtures.

## Acceptance

1. Both tool calls complete without MCP tool errors.
2. Exactly two server-side diagnostics intervals are recorded.
3. Both calls are served by the same MCP worker PID.
4. Both calls use the same Lean server PID.
5. The two server-side diagnostics intervals have positive measured intersection.
6. Upload the JSON report and raw trace as GitHub Actions artifacts, including on failure.

The decisive measurement is inside the server around `AsyncLeanLSPClient.diagnostics`, not merely client-side task overlap or successful tool responses.

## Interpretation

- PASS: this pinned one-server/one-session configuration executed two diagnostic operations concurrently against one shared Lean process.
- FAIL with zero overlap: this configuration did not demonstrate internal concurrency; inspect whether the server dispatches serially or the Lean client serializes access.
- Any tool or process error: implementation/runtime failure, not evidence of serialization.

This does not establish high-load throughput, arbitrary workload safety, production reliability, or formal/physical qualification. No GUI, paid simulation, or Physlib changes.
