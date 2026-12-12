# Revision note

The harness instruments `AsyncLeanLSPClient.diagnostics` inside each MCP server process. Trace records are newline-delimited JSON and use `time.monotonic_ns()` so intervals from the same runner can be compared directly.
