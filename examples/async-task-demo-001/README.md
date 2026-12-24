# EIS-ASYNC-DEMO-001 — durable task handle and polling prototype

**Status:** prototype / local conformance demonstration; not production, not MCP Tasks conformance, not EIS acceptance.

This standard-library Python service demonstrates a specialist service that accepts a bounded task, returns a durable task ID, executes independently in a worker thread, and lets the requester retrieve status, event history, and results later. SQLite persists task state. A service restart requeues tasks recorded as `working`; the example operation is deterministic and safe to replay.

## Run

```bash
python3 server.py --db ./eis-async-demo.sqlite3 --port 8788
```

Submit:

```bash
curl -sS -X POST http://127.0.0.1:8788/tasks \
  -H 'Content-Type: application/json' \
  -d '{"idempotency_key":"demo-001","operation":"sha256_text","input":"hello EIS"}'
```

Poll the returned `status_url`, then retrieve `result_url` and `/tasks/{task_id}/events`.

## Tested behavior

- asynchronous acknowledgement and durable task ID;
- later status and result retrieval by task ID;
- idempotent duplicate submission returns the original task, while key reuse with a different payload is rejected;
- append-only event history;
- SQLite-backed restart recovery for interrupted `working` tasks.

## Explicit limits

- Polling only; no push notifications or subscription.
- HTTP interface only; this is not an MCP server and does not claim MCP Tasks extension support.
- Single-process prototype; no distributed lease, multi-worker fencing, authentication, authorization, or production hardening.
- Recovery replays deterministic work; exactly-once execution is not promised.
- The SHA-256 operation is a harmless demonstration workload, not photonic computation or physical evidence.
- Producer output is not an EIS verdict. Receiver-side validation and human governance remain separate.
