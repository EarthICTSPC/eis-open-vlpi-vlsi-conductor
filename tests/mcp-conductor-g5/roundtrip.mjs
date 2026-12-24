#!/usr/bin/env node
/**
 * G5 live synthetic MCP Tasks client. The MCP Inspector modern-Tasks fixture
 * is the remote service; this client exports a receipt for the G4 Conductor
 * adapter. No producer verdict or EIS acceptance is emitted.
 */
import { readFile, writeFile, mkdir } from "node:fs/promises";

const [endpoint, taskPath, receiptPath] = process.argv.slice(2);
if (!endpoint || !taskPath || !receiptPath) throw new Error("usage: node roundtrip.mjs ENDPOINT TASK.json RECEIPT.json");
const task = JSON.parse(await readFile(taskPath, "utf8"));
const protocolVersion = "2026-07-28";
const taskId = task.task_id;
const correlation = "EIS-G5:" + taskId;
const requestMeta = {
  "io.modelcontextprotocol/protocolVersion": protocolVersion,
  "io.modelcontextprotocol/clientInfo": { name: "eis-g5-conductor-e2e", version: "0.1.0" },
  "io.modelcontextprotocol/clientCapabilities": {
    extensions: { "io.modelcontextprotocol/tasks": {} }
  }
};
const trace = [];
let rpcId = 0;

function parse(raw, type) {
  try { return JSON.parse(raw); } catch {}
  if (type.includes("text/event-stream")) {
    for (const line of raw.split(/\r?\n/).filter(x => x.startsWith("data:"))) {
      try { return JSON.parse(line.slice(5).trim()); } catch {}
    }
  }
  throw new Error("Unparseable MCP response: " + raw.slice(0, 1000));
}
async function rpc(method, params, taskName = null) {
  const id = ++rpcId;
  const headers = {
    "content-type": "application/json",
    "accept": "application/json, text/event-stream",
    "MCP-Protocol-Version": protocolVersion,
    "Mcp-Method": method
  };
  if (taskName) headers["Mcp-Name"] = taskName;
  else if (method === "tools/call") headers["Mcp-Name"] = params.name;
  const response = await fetch(endpoint, {
    method: "POST", headers,
    body: JSON.stringify({ jsonrpc: "2.0", id, method, params: { ...params, _meta: requestMeta } }),
    signal: AbortSignal.timeout(15000)
  });
  const raw = await response.text();
  const payload = parse(raw, response.headers.get("content-type") ?? "");
  trace.push({ method, requestId: id, httpStatus: response.status, headers, payload });
  if (!response.ok || payload.error || payload.id !== id || !payload.result)
    throw new Error(method + " failed: HTTP " + response.status + " " + JSON.stringify(payload));
  return payload.result;
}

const discovery = await rpc("server/discover", {});
if (!discovery.capabilities?.extensions?.["io.modelcontextprotocol/tasks"])
  throw new Error("Tasks extension not advertised");
const created = await rpc("tools/call", {
  name: "modern_task",
  arguments: { message: correlation + " synthetic task execution" }
});
if (created.resultType !== "task" || typeof created.taskId !== "string" || !created.taskId)
  throw new Error("Expected remote CreateTaskResult");
const remoteTaskId = created.taskId;
if (remoteTaskId === taskId) throw new Error("Remote MCP task ID must differ from canonical EIS task ID");
const polls = [];
let terminal;
for (let i = 0; i < 20; i++) {
  const status = await rpc("tasks/get", { taskId: remoteTaskId }, remoteTaskId);
  if (status.taskId !== remoteTaskId) throw new Error("Remote task identity changed");
  polls.push({ taskId: status.taskId, status: status.status, pollIntervalMs: status.pollIntervalMs ?? null });
  if (["completed", "failed", "cancelled"].includes(status.status)) { terminal = status; break; }
  if (!["working", "input_required"].includes(status.status)) throw new Error("Unknown remote status " + status.status);
  await new Promise(resolve => setTimeout(resolve, Number.isInteger(status.pollIntervalMs) ? Math.max(100, status.pollIntervalMs) : 500));
}
if (!terminal || terminal.status !== "completed") throw new Error("Remote task did not complete successfully");
if (polls.length < 1 || polls.some(p => p.taskId !== remoteTaskId)) throw new Error("Poll did not retain remote task handle");
if (trace.filter(x => x.method === "tasks/get").some(x => x.headers["Mcp-Name"] !== remoteTaskId))
  throw new Error("Mcp-Name routing header mismatch");
const resultText = (terminal.result?.content ?? []).filter(x => x.type === "text").map(x => x.text).join("\n");
if (!resultText.includes(correlation)) throw new Error("Canonical EIS task correlation missing from remote result");
const artifact = Buffer.from(JSON.stringify({
  schema: "EIS-G5-SYNTHETIC-RESULT-001",
  eis_task_id: taskId,
  service_task_id: remoteTaskId,
  result_text: resultText
}) + "\n", "utf8");
const receipt = {
  test: "EIS-MCP-TO-CONDUCTOR-E2E-001",
  protocol_version: protocolVersion,
  extension: "io.modelcontextprotocol/tasks",
  eis_task_id: taskId,
  service_task_id: remoteTaskId,
  remote_status: terminal.status,
  polls,
  trace,
  result_text: resultText,
  artifact_base64: artifact.toString("base64"),
  artifact_size_bytes: artifact.length,
  status: "MCP_TASK_COMPLETED"
};
await mkdir(new URL(".", "file://" + receiptPath).pathname, { recursive: true }).catch(() => {});
await writeFile(receiptPath, JSON.stringify(receipt, null, 2) + "\n");
process.stdout.write(JSON.stringify({ status: receipt.status, eis_task_id: taskId, service_task_id: remoteTaskId, polls: polls.length, artifact_size_bytes: artifact.length }) + "\n");
