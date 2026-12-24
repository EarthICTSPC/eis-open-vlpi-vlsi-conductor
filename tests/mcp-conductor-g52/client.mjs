#!/usr/bin/env node
import { spawnSync } from "node:child_process";

const [endpoint, database, action] = process.argv.slice(2);
if (!endpoint || !database || !["create", "resume"].includes(action))
  throw new Error("usage: client.mjs ENDPOINT LEDGER_DB create|resume");

const TASK_ID = "EIS-MCP-G53-TRANSPORT-001";
const ATTEMPT_ID = "g53-attempt-001";
const KEY = "g53-idempotency-" + TASK_ID;
const BRIDGE = "conductor_wood/g52_ledger_bridge.py";
const protocolVersion = "2026-07-28";
const meta = {
  "io.modelcontextprotocol/protocolVersion": protocolVersion,
  "io.modelcontextprotocol/clientInfo": { name: "eis-g53-woodledger-client", version: "0.1.0" },
  "io.modelcontextprotocol/clientCapabilities": { extensions: { "io.modelcontextprotocol/tasks": {} } }
};
let rpcId = 0;

function ledger(command, extra = {}) {
  const args = [BRIDGE, "--db", database, "--task", TASK_ID,
    "--attempt", ATTEMPT_ID, "--key", KEY, command];
  if (extra.remoteId) args.push("--remote-id", extra.remoteId);
  if (extra.reason) args.push("--reason", extra.reason);
  const result = spawnSync("python", args, { encoding: "utf8" });
  if (result.status !== 0) throw new Error("WoodLedger " + command + " failed: " + result.stderr);
  try { return JSON.parse(result.stdout.trim()); }
  catch { throw new Error("WoodLedger returned invalid JSON: " + result.stdout); }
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
    body: JSON.stringify({ jsonrpc: "2.0", id, method, params: { ...params, _meta: meta } }),
    signal: AbortSignal.timeout(12000)
  });
  const raw = await response.text();
  let payload;
  try { payload = JSON.parse(raw); } catch {
    const data = raw.split(/\r?\n/).find(x => x.startsWith("data:"));
    if (data) payload = JSON.parse(data.slice(5).trim());
  }
  if (!response.ok || !payload || payload.error || payload.id !== id || !payload.result)
    throw new Error(method + " invalid response HTTP " + response.status + ": " + raw.slice(0, 500));
  return payload.result;
}
async function poll(remoteId) {
  try {
    for (let i = 0; i < 20; i++) {
      const state = await rpc("tasks/get", { taskId: remoteId }, remoteId);
      if (state.taskId !== remoteId) throw new Error("remote task identity changed");
      if (state.status === "completed") {
        process.stdout.write(JSON.stringify({ status: "COMPLETE", service_task_id: remoteId }) + "\n");
        return 0;
      }
      if (["failed", "cancelled"].includes(state.status))
        throw new Error("remote task terminal status " + state.status);
      await new Promise(resolve => setTimeout(resolve,
        Number.isInteger(state.pollIntervalMs) ? Math.max(100, state.pollIntervalMs) : 500));
    }
    throw new Error("poll limit exceeded");
  } catch (error) {
    process.stdout.write(JSON.stringify({
      status: "POLL_INTERRUPTED", service_task_id: remoteId,
      ledger_state: ledger("reconcile").status, error: String(error)
    }) + "\n");
    return 21;
  }
}

if (action === "resume") {
  const recovered = ledger("reconcile");
  if (recovered.status === "INCONCLUSIVE") {
    process.stdout.write(JSON.stringify({
      status: "INCONCLUSIVE", reason: recovered.reason,
      automatic_retry_permitted: recovered.automatic_retry_permitted,
      source: "WOODLEDGER"
    }) + "\n");
    process.exit(20);
  }
  if (recovered.status !== "RECONCILED" || !recovered.service_task_id)
    throw new Error("WoodLedger does not contain a safely resumable remote task: " + JSON.stringify(recovered));
  process.stdout.write(JSON.stringify({
    status: "RESUMING_FROM_WOODLEDGER",
    service_task_id: recovered.service_task_id,
    source: recovered.source
  }) + "\n");
  process.exit(await poll(recovered.service_task_id));
}

const discovery = await rpc("server/discover", {});
if (!discovery.capabilities?.extensions?.["io.modelcontextprotocol/tasks"])
  throw new Error("Tasks extension not advertised");

// Commit Conductor intent before attempting the remote create call.
const intent = ledger("begin");
if (!["INTENT_RECORDED", "INTENT_ALREADY_RECORDED"].includes(intent.status))
  throw new Error("unexpected create-intent result " + JSON.stringify(intent));
try {
  const created = await rpc("tools/call", {
    name: "modern_task",
    arguments: { message: "EIS-G53:" + TASK_ID + " synthetic ledger integration fault test" }
  });
  if (created.resultType !== "task" || typeof created.taskId !== "string" || !created.taskId)
    throw new Error("expected modern Tasks remote handle");
  if (created.taskId === TASK_ID) throw new Error("remote ID must differ from EIS task ID");
  ledger("observe", { remoteId: created.taskId });
  process.exit(await poll(created.taskId));
} catch (error) {
  ledger("ambiguous", { reason: "MCP_CREATE_RESPONSE_LOST_OR_UNTRUSTWORTHY" });
  process.stdout.write(JSON.stringify({
    status: "INCONCLUSIVE",
    reason: "CREATE_RESPONSE_LOST_OR_UNTRUSTWORTHY",
    automatic_retry_permitted: false,
    source: "WOODLEDGER",
    error: String(error)
  }) + "\n");
  process.exit(20);
}
