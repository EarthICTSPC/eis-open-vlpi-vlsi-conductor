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
1. Python unit tests for admission, idempotency, capacity, cancellation, and evidence boundaries.
2. Official MCP conformance scenarios for server initialization and tools/list, pinned to protocol version `2025-11-25`.
3. An EIS-owned MCP client that calls all five interface tools end to end.

The official reference server's full Everything suite is intentionally not used here: it exercises resources, prompts, sampling, elicitation, and other capabilities outside this EIS interface contract. The official Everything server interoperability experiment remains independently green in `EIS-MCP-CONFORMANCE-001`.

## Strict non-claims

This reference does **not** execute or dispatch workloads. It does not provide durable persistence, distributed coordination, authentication, authorization, tenant isolation, production security, or remote federation. It does not call FlexCompute or Tidy3D, run simulations, generate layouts, fabricate devices, measure hardware, or qualify physical artifacts.

A successful CI run demonstrates only that this experimental EIS MCP interface behaves according to its stated bounded contract and passes the selected official protocol scenarios.

## Next gate

After the interface contract and CI tests are green, review the contract and map it to the existing synthetic scheduler. Scheduler integration must remain a separate change with explicit tests for admission, concurrency limits, cancellation, fairness, and recovery. Real execution and remote dispatch remain disabled until separately specified and authorized.
