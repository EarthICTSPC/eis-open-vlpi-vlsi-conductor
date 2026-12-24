# EIS-G55-LIVE-MCP-LEASE-FENCING-INTEGRATION-001

Status: synthetic integration test / draft evidence gate. EIS acceptance: NOT_ISSUED.

## Objective

Integrate G5.3 WoodLedger-owned remote task identity/recovery with G5.4 concurrent leases and fencing across a live MCP HTTP request boundary. The acceptance question is whether the receiver that performs the externally visible create side effect rejects a stale worker after a newer fencing token takes over.

## Adversarial sequence

1. Worker A and worker B are independent OS processes sharing one task identity and one persistent SQLite WoodLedger.
2. Worker A records the durable create intent and acquires lease token 1.
3. Worker A sends an MCP tools/call through a delay proxy. The proxy holds the request before forwarding it.
4. Worker B acquires the task after A's lease expiry, receiving token 2.
5. Worker B sends an MCP tools/call directly to the receiver. The receiver atomically checks owner/token/expiry and creates one synthetic remote task.
6. The delayed A request is forwarded after takeover. The MCP receiver checks the current lease in the same SQLite transaction as the remote-task side effect and rejects token 1.
7. Worker B's remote task ID is committed to WoodLedger. A new process reconciles the same ID from WoodLedger and calls tasks/get.
8. The scenario verifies exactly one accepted synthetic remote create, stale rejection, task identity continuity and the complete WoodLedger hash chain.

## Boundary and interpretation

The Node HTTP service is a synthetic MCP Tasks receiver implementing the test protocol surface (server/discover, tools/call, tasks/get). It is the component that performs the synthetic remote-task side effect and atomically enforces the fencing token using the same SQLite transaction as the task record. This is stronger than a Conductor-side preflight check, but it is not evidence that arbitrary third-party MCP providers accept or enforce EIS fencing metadata.

The delay proxy demonstrates a request arriving after lease takeover; the receiver—not the proxy—rejects the stale token. The test uses deterministic logical timestamps and single-host SQLite. It does not prove distributed consensus, multi-host clock behavior, network partition safety, fencing of providers that ignore the token, or exactly-once external execution.

## Acceptance criteria

- Two separate OS worker processes participate in the same task lifecycle.
- Worker A obtains token 1; worker B takes over with token 2 after A's expiry.
- The delayed token-1 MCP create request reaches the receiver only after takeover and is rejected by the receiver.
- Token-2 create is accepted exactly once; receiver records one remote task.
- The remote ID is observed in WoodLedger and recovered by a fresh process.
- tasks/get resumes the same remote task ID.
- WoodLedger hash chain verifies.
- G5.4 and G4 regressions pass.
- EIS acceptance remains NOT_ISSUED.

## Evidence

CI artifact contains worker outputs, proxy log, SQLite DB, G5.5 result JSON, G5.4 and G4 regression evidence. CI status is authoritative for this synthetic gate; artifact inspection is a separate custody step.
