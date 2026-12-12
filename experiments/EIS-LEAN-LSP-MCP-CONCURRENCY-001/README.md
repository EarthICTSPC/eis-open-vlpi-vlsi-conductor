# EIS-LEAN-LSP-MCP-CONCURRENCY-001

Status: experimental; no qualification claim.

## Purpose

Test whether the pinned `lean-lsp-mcp` integration preserves independent process execution and actual overlapping Lean diagnostics requests when invoked through MCP stdio sessions.

This is a separate experiment based on the passing EIS leanclient baseline. It does not modify the earlier leanclient experiment, Physlib, Kimina, or any formal contract.

## Pinned inputs

- Lean: `v4.36.0`
- Python: `3.11`
- `lean-lsp-mcp`: source commit `7932203d79db213852db215835bd79c943bb99b0` (release 0.33.0)
- `leanclient`: `0.13.2`
- MCP Python SDK: `2.2.0`
- Transport: two independent MCP stdio server subprocesses
- Project: the minimal fixture from `EIS-LEANCLIENT-LSP-INTEGRATION-001`

## Acceptance criteria

1. Start two independent MCP server processes.
2. Establish two independent MCP client sessions over stdio.
3. Issue `lean_diagnostic_messages` concurrently, one request per session.
4. Instrument the server-side `AsyncLeanLSPClient.diagnostics` method and record monotonic start/end timestamps.
5. Record the MCP worker PID and its Lean server subprocess PID for each diagnostics call.
6. Require two distinct MCP worker PIDs and two distinct Lean server PIDs.
7. Require positive intersection of the two server-side diagnostics intervals.
8. Require both MCP tool calls to complete without an MCP tool error.
9. Upload machine-readable report and raw per-server trace files.

A successful MCP tool response alone does not satisfy the concurrency test. Client-side request overlap alone does not satisfy it either: the decisive interval is measured inside the MCP server around the actual leanclient diagnostics method.

## Interpretation boundary

A pass demonstrates process-isolated concurrency for this two-server stdio configuration on the GitHub Actions runner. It does not establish one MCP server's internal multi-request scaling, large-workload throughput, production reliability, or formal/physical qualification.

No GUI, paid simulation, Physlib changes, or Kimina changes.

### Evidence serialization repair

The server-side JSONL trace writer and final report writer must emit an actual newline delimiter (`\n`), not the two-character backslash-plus-`n` sequence. The acceptance harness reads one JSON object per line; this delimiter is part of the evidence format.
