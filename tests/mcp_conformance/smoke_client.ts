import { writeFile } from "node:fs/promises";
import { performance } from "node:perf_hooks";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";

type Report = {
  experiment: string;
  target: string;
  negotiatedProtocolVersion: string | null;
  serverInfo: unknown;
  toolCount: number;
  toolNames: string[];
  simpleToolCall: "passed";
  concurrentCalls: number;
  concurrentElapsedMs: number;
  concurrencyThresholdMs: number;
  concurrencyCheck: "passed";
};

const url = process.argv[2] ?? "http://127.0.0.1:3000/mcp";
const client = new Client(
  { name: "eis-mcp-conformance-client", version: "0.1.0" },
  { capabilities: {} },
);
const transport = new StreamableHTTPClientTransport(new URL(url));

try {
  await client.connect(transport);

  const listed = await client.listTools();
  if (!listed.tools.length) {
    throw new Error("tools/list returned zero tools");
  }

  const simple = await client.callTool({
    name: "test_simple_text",
    arguments: {},
  });
  if (simple.isError) {
    throw new Error("test_simple_text returned isError=true");
  }

  // The official Everything fixture's progress tool performs two 50 ms
  // waits. Parallel calls should overlap and finish faster than serial calls.
  const start = performance.now();
  const results = await Promise.all([
    client.callTool({ name: "test_tool_with_progress", arguments: {} }),
    client.callTool({ name: "test_tool_with_progress", arguments: {} }),
  ]);
  const elapsed = performance.now() - start;

  if (results.some((result) => result.isError)) {
    throw new Error("one or more concurrent progress-tool calls failed");
  }

  const thresholdMs = 190;
  if (elapsed >= thresholdMs) {
    throw new Error(
      `concurrent calls did not meet overlap threshold: ${elapsed.toFixed(1)} ms >= ${thresholdMs} ms`,
    );
  }

  const report: Report = {
    experiment: "EIS-MCP-CONFORMANCE-001",
    target: url,
    negotiatedProtocolVersion:
      (transport as unknown as { protocolVersion?: string }).protocolVersion ?? null,
    serverInfo: client.getServerVersion() ?? null,
    toolCount: listed.tools.length,
    toolNames: listed.tools.map((tool) => tool.name).sort(),
    simpleToolCall: "passed",
    concurrentCalls: 2,
    concurrentElapsedMs: Number(elapsed.toFixed(2)),
    concurrencyThresholdMs: thresholdMs,
    concurrencyCheck: "passed",
  };

  const json = JSON.stringify(report, null, 2);
  await writeFile("mcp-conformance-report.json", json + "\n", "utf8");
  console.log(json);
} finally {
  await client.close();
}
