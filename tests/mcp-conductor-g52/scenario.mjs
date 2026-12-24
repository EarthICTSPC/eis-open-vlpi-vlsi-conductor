#!/usr/bin/env node
import { spawn } from "node:child_process";
import { readFile, writeFile, rm } from "node:fs/promises";
import { setTimeout as delay } from "node:timers/promises";
import { resolve } from "node:path";

const root = process.cwd();
const dir = resolve("g52-evidence");
await rm(dir, { recursive: true, force: true });
await import("node:fs/promises").then(fs => fs.mkdir(dir, { recursive: true }));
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
const endpoint = "http://127.0.0.1:3223/mcp";
const createJournal = resolve(dir, "lost-create-journal.json");
const createLog = resolve(dir, "lost-create-proxy.jsonl");
let proxyProc = await startProxy("drop_create_response", createLog);
const create1 = await run("node", [client, endpoint, createJournal, "create"]);
if (create1.code !== 20) throw new Error("lost-create first process expected INCONCLUSIVE/20: " + JSON.stringify(create1));
const create2 = await run("node", [client, endpoint, createJournal, "resume"]);
if (create2.code !== 20) throw new Error("lost-create restart expected INCONCLUSIVE/20: " + JSON.stringify(create2));
await stop(proxyProc);
const cj = JSON.parse(await readFile(createJournal, "utf8"));
const createEvents = (await readFile(createLog, "utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
const createCalls = createEvents.filter(x => x.method === "tools/call");
if (cj.phase !== "AMBIGUOUS_CREATE" || cj.remote_create_attempts !== 1 || createCalls.length !== 1 ||
    !createEvents.some(x => x.event === "RESPONSE_DROPPED_AFTER_UPSTREAM_EXECUTION" && x.method === "tools/call" && x.remote_task_id))
  throw new Error("lost-create invariant failed");

const pollJournal = resolve(dir, "lost-poll-journal.json");
const pollLog = resolve(dir, "lost-poll-proxy.jsonl");
proxyProc = await startProxy("drop_first_poll_response", pollLog);
const poll1 = await run("node", [client, endpoint, pollJournal, "create"]);
if (poll1.code !== 21) throw new Error("lost-poll first process expected interrupted/21: " + JSON.stringify(poll1));
const beforeRestart = JSON.parse(await readFile(pollJournal, "utf8"));
if (beforeRestart.phase !== "POLL_INTERRUPTED" || !beforeRestart.service_task_id) throw new Error("remote ID not durably journaled");
const poll2 = await run("node", [client, endpoint, pollJournal, "resume"]);
if (poll2.code !== 0) throw new Error("poll restart did not complete: " + JSON.stringify(poll2));
await stop(proxyProc);
const pj = JSON.parse(await readFile(pollJournal, "utf8"));
const pollEvents = (await readFile(pollLog, "utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
const pollCalls = pollEvents.filter(x => x.method === "tools/call");
const getCalls = pollEvents.filter(x => x.method === "tasks/get");
if (pj.phase !== "COMPLETE" || pj.service_task_id !== beforeRestart.service_task_id ||
    pollCalls.length !== 1 || getCalls.length < 2 ||
    !pollEvents.some(x => x.event === "RESPONSE_DROPPED_AFTER_UPSTREAM_EXECUTION" && x.method === "tasks/get"))
  throw new Error("poll-resume invariant failed");

const result = {
  test: "EIS-G52-LIVE-MCP-TRANSPORT-FAULT-INJECTION-001",
  status: "PASS",
  scope: "Pinned synthetic MCP Inspector modern-Tasks server via live HTTP fault-injection proxy",
  lost_create_response: {
    status: "INCONCLUSIVE",
    proxy_confirmed_upstream_create_response_dropped: true,
    remote_task_created_upstream: true,
    remote_id_not_delivered_to_client: true,
    durable_create_intents: 1,
    tools_call_forwarded: createCalls.length,
    restart_automatic_retry: false
  },
  lost_poll_response: {
    first_process: "POLL_INTERRUPTED",
    restart: "RESUMED_SAME_REMOTE_TASK",
    service_task_id: pj.service_task_id,
    tools_call_forwarded: pollCalls.length,
    tasks_get_forwarded: getCalls.length,
    final_status: pj.phase
  },
  limitations: [
    "Inspector fixture is synthetic, not a production provider.",
    "The create-loss case deliberately remains INCONCLUSIVE; no provider lookup by idempotency key is assumed.",
    "No exactly-once guarantee, distributed leases/fencing, external artifact retrieval, signatures, external anchoring, EIS acceptance or HOTL approval."
  ]
};
await writeFile(resolve(dir, "G52-TRANSPORT-FAULT-RESULT.json"), JSON.stringify(result, null, 2) + "\n");
await writeFile(resolve(dir, "G52-LOST-CREATE-CLIENT-1.json"), create1.stdout);
await writeFile(resolve(dir, "G52-LOST-CREATE-CLIENT-RESTART.json"), create2.stdout);
await writeFile(resolve(dir, "G52-LOST-POLL-CLIENT-1.json"), poll1.stdout);
await writeFile(resolve(dir, "G52-LOST-POLL-CLIENT-RESTART.json"), poll2.stdout);
process.stdout.write(JSON.stringify(result, null, 2) + "\n");
