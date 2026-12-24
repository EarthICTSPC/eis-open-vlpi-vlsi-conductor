#!/usr/bin/env node
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { dirname } from "node:path";

const [endpoint, journalPath, action] = process.argv.slice(2);
if (!endpoint || !journalPath || !["create", "resume"].includes(action))
  throw new Error("usage: client.mjs ENDPOINT JOURNAL create|resume");
const TASK_ID = "EIS-MCP-G52-TRANSPORT-001";
const ATTEMPT_ID = "g52-attempt-001";
const KEY = "g52-idempotency-" + TASK_ID;
const protocolVersion = "2026-07-28";
const meta = {
  "io.modelcontextprotocol/protocolVersion": protocolVersion,
  "io.modelcontextprotocol/clientInfo": { name: "eis-g52-fault-client", version: "0.1.0" },
  "io.modelcontextprotocol/clientCapabilities": { extensions: { "io.modelcontextprotocol/tasks": {} } }
};
let rpcId = 0;
async function persist(value) {
  await mkdir(dirname(journalPath), { recursive: true });
  await writeFile(journalPath, JSON.stringify(value, null, 2) + "\n");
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
async function poll(remoteId, journal) {
  try {
    for (let i = 0; i < 20; i++) {
      const state = await rpc("tasks/get", { taskId: remoteId }, remoteId);
      if (state.taskId !== remoteId) throw new Error("remote task identity changed");
      journal.last_remote_status = state.status;
      journal.phase = "REMOTE_ID_KNOWN";
      await persist(journal);
      if (state.status === "completed") {
        journal.phase = "COMPLETE";
        journal.result_text = (state.result?.content ?? []).filter(x => x.type === "text").map(x => x.text).join("\n");
        await persist(journal);
        process.stdout.write(JSON.stringify({ status: "COMPLETE", service_task_id: remoteId }) + "\n");
        return 0;
      }
      if (["failed", "cancelled"].includes(state.status)) throw new Error("remote task terminal status " + state.status);
      await new Promise(resolve => setTimeout(resolve, Number.isInteger(state.pollIntervalMs) ? Math.max(100, state.pollIntervalMs) : 500));
    }
    throw new Error("poll limit exceeded");
  } catch (error) {
    journal.phase = "POLL_INTERRUPTED";
    journal.poll_error = String(error);
    await persist(journal);
    process.stdout.write(JSON.stringify({ status: "POLL_INTERRUPTED", service_task_id: remoteId }) + "\n");
    return 21;
  }
}
if (action === "resume") {
  const journal = JSON.parse(await readFile(journalPath, "utf8"));
  if (journal.phase === "AMBIGUOUS_CREATE") {
    process.stdout.write(JSON.stringify({
      status: "INCONCLUSIVE", reason: "CREATE_RESPONSE_LOST_REMOTE_ID_UNKNOWN",
      automatic_retry_permitted: false, remote_create_attempts: journal.remote_create_attempts
    }) + "\n");
    process.exit(20);
  }
  if (!["REMOTE_ID_KNOWN", "POLL_INTERRUPTED"].includes(journal.phase) || !journal.service_task_id)
    throw new Error("journal is not safely resumable");
  process.exit(await poll(journal.service_task_id, journal));
}
let journal = {
  task_id: TASK_ID, attempt_id: ATTEMPT_ID, idempotency_key: KEY,
  phase: "CREATE_INTENT", remote_create_attempts: 1, created_at: new Date().toISOString()
};
await persist(journal);
try {
  const discovery = await rpc("server/discover", {});
  if (!discovery.capabilities?.extensions?.["io.modelcontextprotocol/tasks"])
    throw new Error("Tasks extension not advertised");
  const created = await rpc("tools/call", {
    name: "modern_task",
    arguments: { message: "EIS-G52:" + TASK_ID + " synthetic transport fault test" }
  });
  if (created.resultType !== "task" || typeof created.taskId !== "string" || !created.taskId)
    throw new Error("expected modern Tasks remote handle");
  if (created.taskId === TASK_ID) throw new Error("remote ID must differ from EIS task ID");
  journal.phase = "REMOTE_ID_KNOWN";
  journal.service_task_id = created.taskId;
  await persist(journal);
  process.exit(await poll(created.taskId, journal));
} catch (error) {
  journal.phase = "AMBIGUOUS_CREATE";
  journal.create_error = String(error);
  await persist(journal);
  process.stdout.write(JSON.stringify({
    status: "INCONCLUSIVE", reason: "CREATE_RESPONSE_LOST_OR_UNTRUSTWORTHY",
    automatic_retry_permitted: false, remote_create_attempts: journal.remote_create_attempts
  }) + "\n");
  process.exit(20);
}
