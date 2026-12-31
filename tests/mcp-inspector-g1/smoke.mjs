#!/usr/bin/env node
/**
 * EIS G1 smoke: interrogate the pinned MCP Inspector modern-Tasks fixture.
 * This is discovery/tools-list only; it does not create or execute a task.
 */
import { mkdir, writeFile } from "node:fs/promises";

const endpoint = process.argv[2] ?? "http://127.0.0.1:3222/mcp";
const protocolVersion = "2026-07-28";
const clientMeta = {
  "io.modelcontextprotocol/protocolVersion": protocolVersion,
  "io.modelcontextprotocol/clientInfo": {
    name: "eis-mcp-inspector-g1-smoke",
    version: "0.1.0"
  },
  "io.modelcontextprotocol/clientCapabilities": {}
};

async function rpc(method, id) {
  const body = {
    jsonrpc: "2.0",
    id,
    method,
    params: { _meta: clientMeta }
  };
  let response;
  for (let attempt = 0; attempt < 30; attempt += 1) {
    try {
      response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "content-type": "application/json",
          "accept": "application/json, text/event-stream",
          "MCP-Protocol-Version": protocolVersion,
          "Mcp-Method": method
        },
        body: JSON.stringify(body),
        signal: AbortSignal.timeout(10000)
      });
      break;
    } catch (error) {
      if (attempt === 29) throw error;
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
  }
  const text = await response.text();
  let payload;
  try {
    payload = JSON.parse(text);
  } catch {
    throw new Error(`${method}: expected JSON response, HTTP ${response.status}: ${text.slice(0, 1000)}`);
  }
  if (!response.ok) {
    throw new Error(`${method}: HTTP ${response.status}: ${JSON.stringify(payload)}`);
  }
  if (payload.error) {
    throw new Error(`${method}: JSON-RPC error: ${JSON.stringify(payload.error)}`);
  }
  if (payload.id !== id || !payload.result) {
    throw new Error(`${method}: malformed JSON-RPC response: ${JSON.stringify(payload)}`);
  }
  return { httpStatus: response.status, payload };
}

const report = {
  test: "EIS-MCP-INTEROPERABILITY-TEST-001 / G1",
  status: "FAIL",
  endpoint,
  protocolVersion,
  checks: {}
};

try {
  const discovery = await rpc("server/discover", 1);
  const result = discovery.payload.result;
  const extension = result.capabilities?.extensions?.["io.modelcontextprotocol/tasks"];
  if (!Array.isArray(result.supportedVersions) || !result.supportedVersions.includes(protocolVersion)) {
    throw new Error(`server/discover did not advertise ${protocolVersion}: ${JSON.stringify(result.supportedVersions)}`);
  }
  if (!extension || typeof extension !== "object") {
    throw new Error("server/discover did not advertise capabilities.extensions.io.modelcontextprotocol/tasks");
  }
  report.checks.discovery = {
    status: "PASS",
    httpStatus: discovery.httpStatus,
    supportedVersions: result.supportedVersions,
    tasksExtension: extension,
    serverInfo: result._meta?.["io.modelcontextprotocol/serverInfo"] ?? null
  };

  const tools = await rpc("tools/list", 2);
  const names = (tools.payload.result.tools ?? []).map(tool => tool.name).sort();
  for (const required of ["modern_task", "modern_input_task"]) {
    if (!names.includes(required)) {
      throw new Error(`tools/list did not expose required fixture tool ${required}; received: ${names.join(", ")}`);
    }
  }
  report.checks.toolsList = {
    status: "PASS",
    httpStatus: tools.httpStatus,
    toolNames: names,
    requiredModernTasksTools: ["modern_task", "modern_input_task"]
  };
  report.status = "PASS";
} catch (error) {
  report.error = error instanceof Error ? error.message : String(error);
  process.exitCode = 1;
} finally {
  await mkdir("g1-evidence", { recursive: true });
  await writeFile("g1-evidence/G1-SMOKE-RESULT.json", JSON.stringify(report, null, 2) + "\n");
  process.stdout.write(JSON.stringify(report, null, 2) + "\n");
}
