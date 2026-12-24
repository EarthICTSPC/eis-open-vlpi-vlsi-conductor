#!/usr/bin/env node
import http from "node:http";
import { appendFile } from "node:fs/promises";

const upstream = process.env.EIS_G52_UPSTREAM ?? "http://127.0.0.1:3222/mcp";
const mode = process.env.EIS_G52_FAULT_MODE ?? "none";
const logPath = process.env.EIS_G52_PROXY_LOG ?? "g52-proxy.jsonl";
let dropped = false;

function methodOf(req, body) {
  try { return req.headers["mcp-method"] ?? JSON.parse(body).method ?? "unknown"; }
  catch { return req.headers["mcp-method"] ?? "unknown"; }
}
function parsePayload(raw) {
  try { return JSON.parse(raw); } catch {}
  for (const line of raw.split(/\r?\n/)) {
    if (line.startsWith("data:")) { try { return JSON.parse(line.slice(5).trim()); } catch {} }
  }
  return null;
}
async function log(entry) {
  await appendFile(logPath, JSON.stringify({ at: new Date().toISOString(), ...entry }) + "\n");
}

const server = http.createServer(async (req, res) => {
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const body = Buffer.concat(chunks);
  const method = methodOf(req, body.toString("utf8"));
  try {
    const upstreamResponse = await fetch(upstream, {
      method: req.method,
      headers: Object.fromEntries(Object.entries(req.headers)
        .filter(([k]) => !["host", "connection", "content-length"].includes(k))),
      body: req.method === "GET" || req.method === "HEAD" ? undefined : body,
      signal: AbortSignal.timeout(20000)
    });
    const responseBody = Buffer.from(await upstreamResponse.arrayBuffer());
    const payload = parsePayload(responseBody.toString("utf8"));
    const shouldDrop = !dropped && (
      (mode === "drop_create_response" && method === "tools/call") ||
      (mode === "drop_first_poll_response" && method === "tasks/get")
    );
    if (shouldDrop) {
      dropped = true;
      await log({
        event: "RESPONSE_DROPPED_AFTER_UPSTREAM_EXECUTION",
        mode, method, upstream_status: upstreamResponse.status,
        remote_task_id: payload?.result?.taskId ?? payload?.result?.task?.taskId ?? null,
        request_body: body.toString("utf8")
      });
      res.destroy();
      return;
    }
    await log({ event: "RESPONSE_FORWARDED", mode, method, upstream_status: upstreamResponse.status });
    res.writeHead(upstreamResponse.status, Object.fromEntries(upstreamResponse.headers.entries()));
    res.end(responseBody);
  } catch (error) {
    await log({ event: "PROXY_ERROR", method, error: String(error) });
    if (!res.destroyed) { res.writeHead(502); res.end("fault proxy upstream error"); }
  }
});
server.listen(3223, "127.0.0.1", () => {
  process.stdout.write(JSON.stringify({ listening: "http://127.0.0.1:3223/mcp", upstream, mode }) + "\n");
});
process.on("SIGTERM", () => server.close(() => process.exit(0)));
