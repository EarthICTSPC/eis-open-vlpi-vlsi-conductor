# EIS-LEAN-LSP-MCP-CONCURRENCY-SCALE-001

Status: experimental; no production or qualification claim.

## Question
How does one initialized stdio MCP server and one shared Lean server behave under 2, 4, 8, and 16 simultaneous diagnostic tool calls?

## Method
- Lean v4.36.0; Python 3.11.
- lean-lsp-mcp 0.33.0 at source commit 7932203d79db213852db215835bd79c943bb99b0.
- leanclient 0.13.2; MCP SDK 2.2.0.
- One MCP server process, one ClientSession, one shared Lean server.
- Three repetitions at each concurrency level; 90 diagnostic calls total.
- Record per-call client latency, success/error, server-side diagnostic intervals, worker PID, and Lean PID.
- Upload machine-readable JSON report and raw JSONL trace even on failure.

## Interpretation
The test distinguishes client-side overlap from server-side overlap. The report records observed peak simultaneous server-side diagnostics; it does not assume the server achieved the requested concurrency level. A PASS means all 90 tool calls completed without errors and every server diagnostic was traced. It does not mean peak concurrency reached 16.

This is a bounded load experiment, not a throughput benchmark, reliability qualification, or proof that arbitrary Lean operations are concurrency-safe. No GUI, Physlib changes, or paid simulations.
