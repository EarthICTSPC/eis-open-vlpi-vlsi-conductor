# EIS-ASYNC-DEMO-001 — durable specialist-service task handle and polling prototype

**Status:** prototype / local conformance demonstration; not production, not MCP Tasks conformance, not EIS acceptance.

This standard-library Python service demonstrates a specialist service that accepts an EIS task ID, returns a durable service-task ID bound to it, executes independently in a worker thread, and lets the requester retrieve status, event history, and results later. SQLite persists service-local task state. A service restart requeues tasks recorded as `working`; the example operation is deterministic and safe to replay.

The EIS Conductor remains the owner of the canonical EIS task lifecycle and acceptance decision. This service's `service_task_id` is a remote/service-local handle, not a replacement EIS task ID or Conductor ledger record.

## Run

```bash
python3 server.py --db ./eis-async-demo.sqlite3 --port 8788
```

Submit:

```bash
curl -sS -X POST http://127.0.0.1:8788/tasks \
  -H 'Content-Type: application/json' \
  -d '{"eis_task_id":"EIS-DEMO-001","idempotency_key":"demo-001","operation":"sha256_text","input":"hello EIS"}'
```

Poll the returned `status_url`, then retrieve `result_url` and `/tasks/{service_task_id}/events`.

## Tested behavior

- asynchronous acknowledgement and durable service-task ID bound to an EIS task ID;
- later status and result retrieval by service-task ID;
- idempotent duplicate submission returns the original task, while key reuse with a different payload is rejected;
- ordered event history can be retrieved;
- SQLite-backed restart recovery for interrupted `working` tasks.

## Explicit limits

- Polling only; no push notifications or subscription.
- HTTP interface only; this is not an MCP server and does not claim MCP Tasks extension support.
- Single-process prototype; no distributed lease, multi-worker fencing, authentication, authorization, or production hardening.
- Recovery replays deterministic work; exactly-once execution is not promised.
- The SHA-256 operation is a harmless demonstration workload, not photonic computation or physical evidence.
- Producer output is not an EIS verdict. Receiver-side validation and human governance remain separate.
