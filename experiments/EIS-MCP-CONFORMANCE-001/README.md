# EIS-MCP-CONFORMANCE-001

**Status:** experimental, CI-only  
**Branch:** `eis-mcp-conformance-001`  
**Purpose:** independently verify EIS-side MCP client interoperability and exercise the official MCP conformance framework while the FlexCompute remote endpoint investigation remains blocked.

## Scope

This experiment uses the official Model Context Protocol conformance project's TypeScript Everything reference server, started locally inside GitHub Actions. It does not call FlexCompute, Tidy3D, a paid simulation service, or any production EIS operator.

The workflow has two independent checks:

1. Run the official MCP conformance framework against the official Everything reference server (server-side conformance).
2. Run a small EIS-owned TypeScript MCP client against that server:
   - initialize and negotiate a session;
   - list tools and require a non-empty result;
   - call the harmless `test_simple_text` tool;
   - invoke two `test_tool_with_progress` calls concurrently and record elapsed wall time.

The Everything server's progress tool has two fixed 50 ms waits. A concurrent pair should complete materially faster than a serial pair. This is a bounded local protocol/concurrency test, not a throughput benchmark.

## Protocol version

The conformance command explicitly targets MCP protocol version `2025-11-25`. The server and SDK package versions are recorded in the CI logs. A later protocol version should be evaluated as a separate compatibility run.

## Evidence

GitHub Actions uploads `mcp-conformance-report.json` as an artifact. The report records the negotiated protocol version, server identity, tool names, harmless tool-call result, and concurrent-call duration.

## Acceptance boundary

A passing run demonstrates that this EIS test client can initialize, discover tools, invoke the selected safe tools, and issue overlapping requests against the official local Everything server. It also demonstrates that the official conformance harness can execute against that reference server.

It does **not** demonstrate:
- FlexCompute endpoint health, URL correctness, authentication acceptance, or Tidy3D MCP compatibility;
- remote/federated execution, durable scheduling, production security, or multi-tenant isolation;
- Tidy3D simulation capability, paid cloud execution, photonic design correctness, or physical qualification.

The Tian lowering branch and its acceptance gates are intentionally independent and unchanged.
