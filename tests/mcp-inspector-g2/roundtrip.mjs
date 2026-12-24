#!/usr/bin/env node
/**
 * EIS G2: isolated MCP 2026-07-28 Tasks client round trip.
 * This is a protocol client probe, not a production EIS adapter or Conductor.
 */
import { mkdir, writeFile } from "node:fs/promises";

const endpoint = process.argv[2] ?? "http://127.0.0.1:3222/mcp";
const protocolVersion = "2026-07-28";
const canonicalEisTaskId = "EIS-MCP-G2-ROUNDTRIP-001";
const correlationText = `EIS synthetic correlation ${canonicalEisTaskId}`;
const clientCapabilities = {
  extensions: { "io.modelcontextprotocol/tasks": {} }
};
const requestMeta = {
  "io.modelcontextprotocol/protocolVersion": protocolVersion,
  "io.modelcontextprotocol/clientInfo": {
    name: "eis-mcp-g2-isolated-client",
    version: "0.1.0"
  },
  "io.modelcontextprotocol/clientCapabilities": clientCapabilities
};
const report = {
  test: "EIS-MCP-INTEROPERABILITY-TEST-001 / G2",
  status: "FAIL",
  endpoint,
  protocolVersion,
  extension: "io.modelcontextprotocol/tasks",
  canonicalEisTaskId,
  client: { name: "eis-mcp-g2-isolated-client", version: "0.1.0" },
  trace: [],
  assertions: {}
};
let rpcId = 0;

function parseResponseBody(raw, contentType) {
  try { return JSON.parse(raw); } catch {}
  if (contentType.includes("text/event-stream")) {
    const data = raw.split(/\r?\n/).filter(line => line.startsWith("data:"))
      .map(line => line.slice(5).trim()).filter(Boolean);
    for (const item of data) {
      try { return JSON.parse(item); } catch {}
    }
  }
  throw new Error(`Response was not JSON or a JSON SSE data event: ${raw.slice(0, 1200)}`);
}

async function rpc(method, params, { taskId } = {}) {
  const id = ++rpcId;
  const body = {
    jsonrpc: "2.0",
    id,
    method,
    params: { ...params, _meta: requestMeta }
  };
  const headers = {
    "content-type": "application/json",
    "accept": "application/json, text/event-stream",
    "MCP-Protocol-Version": protocolVersion,
    "Mcp-Method": method
  };
  // 2026-07-28 Streamable HTTP routes named tools/call by tool name
  // and Tasks methods by the taskId being addressed.
  if (taskId) headers["Mcp-Name"] = taskId;
  else if (method === "tools/call" && typeof params.name === "string") {
    headers["Mcp-Name"] = params.name;
  }

  let response;
  for (let attempt = 0; attempt < 30; attempt += 1) {
    try {
      response = await fetch(endpoint, {
        method: "POST",
        headers,
        body: JSON.stringify(body),
        signal: AbortSignal.timeout(15000)
      });
      break;
    } catch (error) {
      if (attempt === 29) throw new Error(`Fixture did not become reachable after 30 attempts: ${error instanceof Error ? error.message : String(error)}`);
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
  }
  const raw = await response.text();
  const payload = parseResponseBody(raw, response.headers.get("content-type") ?? "");
  const trace = {
    request: { method, id, params: body.params, headers },
    response: { httpStatus: response.status, contentType: response.headers.get("content-type"), payload }
  };
  report.trace.push(trace);
  if (!response.ok) throw new Error(`${method}: HTTP ${response.status}: ${JSON.stringify(payload)}`);
  if (payload.error) throw new Error(`${method}: JSON-RPC error: ${JSON.stringify(payload.error)}`);
  if (payload.id !== id || !payload.result) {
    throw new Error(`${method}: malformed JSON-RPC response: ${JSON.stringify(payload)}`);
  }
  return payload.result;
}

try {
  const discovery = await rpc("server/discover", {});
  const advertised = discovery.capabilities?.extensions?.["io.modelcontextprotocol/tasks"];
  if (!advertised || typeof advertised !== "object") {
    throw new Error("Server did not advertise io.modelcontextprotocol/tasks in server/discover");
  }
  report.assertions.serverAdvertisesTasksExtension = "PASS";

  const created = await rpc("tools/call", {
    name: "modern_task",
    arguments: { message: correlationText }
  });
  if (created.resultType !== "task" || typeof created.taskId !== "string" || !created.taskId) {
    throw new Error(`tools/call did not return a CreateTaskResult: ${JSON.stringify(created)}`);
  }
  const remoteTaskId = created.taskId;
  report.remoteTaskId = remoteTaskId;
  report.localIdentityBinding = {
    canonicalEisTaskId,
    serviceTaskId: remoteTaskId,
    bindingScope: "single isolated G2 process; not Conductor persistence"
  };
  report.assertions.taskCreationReturnsRemoteHandle = "PASS";
  report.assertions.remoteHandleDistinctFromCanonicalId = remoteTaskId !== canonicalEisTaskId ? "PASS" : "FAIL";
  if (remoteTaskId === canonicalEisTaskId) throw new Error("Fixture remote task ID unexpectedly equals canonical EIS task ID");

  const allowedStatuses = new Set(["working", "input_required", "completed", "failed", "cancelled"]);
  let terminal = null;
  const polls = [];
  for (let n = 0; n < 20; n += 1) {
    const task = await rpc("tasks/get", { taskId: remoteTaskId }, { taskId: remoteTaskId });
    if (task.taskId !== remoteTaskId) throw new Error("tasks/get returned a different taskId");
    if (!allowedStatuses.has(task.status)) throw new Error(`Unknown task status: ${task.status}`);
    polls.push({ taskId: task.taskId, status: task.status, pollIntervalMs: task.pollIntervalMs ?? null });
    if (["completed", "failed", "cancelled"].includes(task.status)) {
      terminal = task;
      break;
    }
    const delay = Number.isInteger(task.pollIntervalMs) ? Math.max(100, task.pollIntervalMs) : 500;
    await new Promise(resolve => setTimeout(resolve, delay));
  }
  report.polls = polls;
  if (!terminal) throw new Error("Task did not reach a terminal state within 20 polls");
  report.terminalStatus = terminal.status;
  if (terminal.status !== "completed") throw new Error(`Task reached non-success terminal state ${terminal.status}`);
  report.assertions.pollUsesSameRemoteHandle = "PASS";
  report.assertions.tasksRequestsCarryMcpName = report.trace
    .filter(x => x.request.method === "tasks/get")
    .every(x => x.request.headers["Mcp-Name"] === remoteTaskId) ? "PASS" : "FAIL";
  if (report.assertions.tasksRequestsCarryMcpName !== "PASS") throw new Error("Mcp-Name did not equal taskId on every tasks/get request");

  const resultText = (terminal.result?.content ?? [])
    .filter(item => item.type === "text")
    .map(item => item.text)
    .join("\n");
  if (!resultText.includes(correlationText)) {
    throw new Error(`Completed task result did not preserve the correlation marker: ${resultText}`);
  }
  report.resultText = resultText;
  report.assertions.canonicalCorrelationSurvivesRoundTrip = "PASS";
  report.assertions.resultRetrievedInlineFromTasksGet = "PASS";
  report.assertions.noEisAcceptanceIssued = "PASS";
  report.assertions.noLegacyTasksResultMethodUsed = "PASS";
  report.status = "PASS";
} catch (error) {
  report.error = error instanceof Error ? error.message : String(error);
  process.exitCode = 1;
} finally {
  await mkdir("g2-evidence", { recursive: true });
  await writeFile("g2-evidence/G2-ROUNDTRIP-TRACE.json", JSON.stringify(report, null, 2) + "\n");
  process.stdout.write(JSON.stringify(report, null, 2) + "\n");
}
