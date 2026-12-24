#!/usr/bin/env node
import { spawn } from "node:child_process";
import { readFile, writeFile, rm, mkdir } from "node:fs/promises";
import { resolve } from "node:path";

const root = process.cwd();
const dir = resolve("g53-evidence");
await rm(dir, { recursive: true, force: true });
await mkdir(dir, { recursive: true });
const client = resolve("tests/mcp-conductor-g52/client.mjs");
const proxy = resolve("tests/mcp-conductor-g52/fault-proxy.mjs");
function run(cmd, args, env = {}) {
  return new Promise((resolveRun, reject) => {
    const p = spawn(cmd, args, { cwd: root, env: { ...process.env, ...env }, stdio: ["ignore", "pipe", "pipe"] });
    let stdout = "", stderr = "";
    p.stdout.on("data", x => stdout += x); p.stderr.on("data", x => stderr += x);
    p.on("error", reject); p.on("close", code => resolveRun({ code, stdout, stderr }));
  });
}
async function startProxy(mode, log) {
  const p = spawn("node", [proxy], { cwd: root, env: { ...process.env,
    EIS_G52_FAULT_MODE: mode, EIS_G52_PROXY_LOG: log,
    EIS_G52_UPSTREAM: "http://127.0.0.1:3222/mcp"
  }, stdio: ["ignore", "pipe", "pipe"] });
  await new Promise((resolveReady, reject) => {
    let done = false;
    const timer = setTimeout(() => { if (!done) reject(new Error("proxy startup timeout")); }, 5000);
    p.stdout.on("data", data => { if (!done && data.toString().includes("listening")) { done = true; clearTimeout(timer); resolveReady(); } });
    p.on("error", reject);
    p.on("close", code => { if (!done) reject(new Error("proxy exited " + code)); });
  });
  return p;
}
async function stop(p) { p.kill("SIGTERM"); await new Promise(r => p.once("close", r)); }
async function inspect(db) {
  const result = await run("python", ["conductor_wood/g52_ledger_bridge.py",
    "--db", db, "--task", "EIS-MCP-G53-TRANSPORT-001",
    "--attempt", "g53-attempt-001", "--key", "g53-idempotency-EIS-MCP-G53-TRANSPORT-001",
    "inspect"]);
  if (result.code !== 0) throw new Error("ledger inspect failed: " + result.stderr);
  return JSON.parse(result.stdout.trim());
}
const endpoint = "http://127.0.0.1:3223/mcp";
const createDb = resolve(dir, "lost-create-woodledger.sqlite");
const createLog = resolve(dir, "lost-create-proxy.jsonl");
let proxyProc = await startProxy("drop_create_response", createLog);
const create1 = await run("node", [client, endpoint, createDb, "create"]);
if (create1.code !== 20) throw new Error("lost-create expected INCONCLUSIVE/20: " + JSON.stringify(create1));
const create2 = await run("node", [client, endpoint, createDb, "resume"]);
if (create2.code !== 20) throw new Error("lost-create restart expected INCONCLUSIVE/20: " + JSON.stringify(create2));
await stop(proxyProc);
const createLedger = await inspect(createDb);
const createEvents = (await readFile(createLog, "utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
const createCalls = createEvents.filter(x => x.method === "tools/call");
const createTypes = createLedger.events.map(x => x.event_type);
if (createLedger.chain.valid !== true ||
    createTypes.filter(x => x === "REMOTE_TASK_CREATE_INTENT").length !== 1 ||
    createTypes.filter(x => x === "REMOTE_TASK_CREATE_AMBIGUOUS").length !== 1 ||
    createTypes.includes("REMOTE_TASK_ID_OBSERVED") ||
    createCalls.length !== 1 ||
    !createEvents.some(x => x.event === "RESPONSE_DROPPED_AFTER_UPSTREAM_EXECUTION" && x.method === "tools/call" && x.remote_task_id))
  throw new Error("WoodLedger lost-create invariant failed");

const pollDb = resolve(dir, "lost-poll-woodledger.sqlite");
const pollLog = resolve(dir, "lost-poll-proxy.jsonl");
proxyProc = await startProxy("drop_first_poll_response", pollLog);
const poll1 = await run("node", [client, endpoint, pollDb, "create"]);
if (poll1.code !== 21) throw new Error("lost-poll expected interrupted/21: " + JSON.stringify(poll1));
const ledgerBeforeRestart = await inspect(pollDb);
const observed = ledgerBeforeRestart.events.filter(x => x.event_type === "REMOTE_TASK_ID_OBSERVED");
if (ledgerBeforeRestart.chain.valid !== true || observed.length !== 1)
  throw new Error("remote ID not durably recorded in WoodLedger");
const remoteId = observed[0].payload.service_task_id;
const poll2 = await run("node", [client, endpoint, pollDb, "resume"]);
if (poll2.code !== 0) throw new Error("poll restart did not complete: " + JSON.stringify(poll2));
await stop(proxyProc);
const pollLedger = await inspect(pollDb);
const pollEvents = (await readFile(pollLog, "utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
const pollCalls = pollEvents.filter(x => x.method === "tools/call");
const getCalls = pollEvents.filter(x => x.method === "tasks/get");
if (pollLedger.chain.valid !== true ||
    pollLedger.events.filter(x => x.event_type === "REMOTE_TASK_CREATE_INTENT").length !== 1 ||
    pollLedger.events.filter(x => x.event_type === "REMOTE_TASK_ID_OBSERVED").length !== 1 ||
    pollLedger.events.filter(x => x.event_type === "REMOTE_TASK_CREATE_AMBIGUOUS").length !== 0 ||
    pollLedger.events.filter(x => x.event_type === "REMOTE_TASK_ID_OBSERVED")[0].payload.service_task_id !== remoteId ||
    pollCalls.length !== 1 || getCalls.length < 2 ||
    !pollEvents.some(x => x.event === "RESPONSE_DROPPED_AFTER_UPSTREAM_EXECUTION" && x.method === "tasks/get"))
  throw new Error("WoodLedger poll-resume invariant failed");

const result = {
  test: "EIS-G53-LIVE-MCP-CONDUCTOR-LEDGER-RECOVERY-001",
  status: "PASS",
  scope: "Live MCP Streamable HTTP transport + pinned Inspector fixture + append-only SQLite WoodLedger",
  lost_create_response: {
    status: "INCONCLUSIVE",
    durable_ledger_events: createTypes,
    chain_valid: createLedger.chain.valid,
    tools_call_forwarded: createCalls.length,
    restart_automatic_retry: false
  },
  lost_poll_response: {
    first_process: "POLL_INTERRUPTED",
    restart: "RESUMED_FROM_WOODLEDGER",
    service_task_id: remoteId,
    durable_ledger_events: pollLedger.events.map(x => x.event_type),
    chain_valid: pollLedger.chain.valid,
    tools_call_forwarded: pollCalls.length,
    tasks_get_forwarded: getCalls.length,
    final_status: "COMPLETE"
  },
  limitations: [
    "Inspector fixture is synthetic, not a production provider.",
    "Lost create remains INCONCLUSIVE because no provider-side lookup by idempotency key is assumed.",
    "Single-process CI test; no distributed lease/fencing or concurrent writers.",
    "No exactly-once guarantee, external artifact retrieval, signed receipts, external anchoring, EIS acceptance or HOTL approval."
  ]
};
await writeFile(resolve(dir, "G53-LEDGER-RECOVERY-RESULT.json"), JSON.stringify(result, null, 2) + "\n");
await writeFile(resolve(dir, "G53-LOST-CREATE-CLIENT-1.json"), create1.stdout);
await writeFile(resolve(dir, "G53-LOST-CREATE-CLIENT-RESTART.json"), create2.stdout);
await writeFile(resolve(dir, "G53-LOST-POLL-CLIENT-1.json"), poll1.stdout);
await writeFile(resolve(dir, "G53-LOST-POLL-CLIENT-RESTART.json"), poll2.stdout);
process.stdout.write(JSON.stringify(result, null, 2) + "\n");
