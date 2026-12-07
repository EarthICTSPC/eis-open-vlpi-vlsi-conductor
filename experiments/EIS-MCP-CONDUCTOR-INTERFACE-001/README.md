# EIS-MCP-CONDUCTOR-INTERFACE-001

**Status:** experimental reference implementation  
**Version:** 0.1.0  
**Branch:** `eis-mcp-conductor-interface-001`

## Purpose

Define and exercise an EIS-owned MCP interface for bounded workload admission and evidence retrieval. This is the next layer after `EIS-MCP-CONFORMANCE-001`, which established EIS client interoperability with the official MCP reference server.

## Five MCP operations

| Tool | Purpose |
|---|---|
| `get_capabilities` | Describe supported operations and explicit execution boundaries |
| `submit_workload` | Admit an inert request by workload class, SHA-256 manifest digest, and idempotency key |
| `inspect_job` | Read the in-memory admission record |
| `cancel_job` | Cancel a queued request |
| `retrieve_evidence` | Retrieve the admission receipt and evidence limitations |

## Deterministic behavior

- Four outstanding queued requests maximum by default.
- Idempotent replay returns the original job for the same key and same request.
- Reusing an idempotency key for a different request is rejected.
- Capacity exhaustion is explicit; cancellation releases a queued slot.
- Unknown jobs and malformed manifest digests are rejected.
- State is in-memory only and disappears when the process exits.

## CI evidence

GitHub Actions runs:
1. Python unit tests for admission, idempotency, capacity, cancellation, evidence boundaries, concurrent requests, and process-restart behavior.
2. Official MCP conformance scenarios for server initialization and tools/list, pinned to protocol version `2025-11-25`.
3. An EIS-owned MCP client that calls all five interface tools end to end and submits two requests concurrently through Streamable HTTP.

The official reference server's full Everything suite is intentionally not used here: it exercises resources, prompts, sampling, elicitation, and other capabilities outside this EIS interface contract. The official Everything server interoperability experiment remains independently green in `EIS-MCP-CONFORMANCE-001`.

## Strict non-claims

This reference does **not** execute or dispatch workloads. It does not provide durable persistence, distributed coordination, authentication, authorization, tenant isolation, production security, or remote federation. It does not call FlexCompute or Tidy3D, run simulations, generate layouts, fabricate devices, measure hardware, or qualify physical artifacts.

A successful CI run demonstrates only that this experimental EIS MCP interface behaves according to its stated bounded contract and passes the selected official protocol scenarios.

## Scheduler integration boundary

The separate `eis-conductor-federated-scheduler-001` workstream currently provides finite-state TLA+ models and bounded model-checking evidence for recovery, tenant fairness, and weighted scheduling. It does not expose an importable runtime scheduler module on which this MCP reference server can safely depend. Therefore this interface currently implements only its own bounded in-memory admission gate; it is not represented as integrated with the TLA+ models.

The next engineering gate is to define and implement an explicit runtime scheduler adapter, then test the mapping from MCP admission records to scheduler states. Required coverage includes bounded admission, concurrent submissions, cancellation, fairness, worker-loss/retry behavior, idempotent completion, and restart/durability semantics. The existing TLA+ results remain specification/model evidence, not runtime implementation evidence. Real execution and remote dispatch remain disabled until separately specified and authorized.
