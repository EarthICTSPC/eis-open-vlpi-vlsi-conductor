# EIS-G57-DISPOSABLE-WRITE-SIDE-EFFECT-001

Status: draft evidence gate. EIS acceptance: NOT_ISSUED.

## Objective

Test the EIS WoodLedger-backed fence proxy against a separate, write-capable MCP specialist process with actual persistent remote-side effects. Unlike G5.6's read-only peer, this test creates, reads, mutates (attempted stale update), and deletes a disposable object in the specialist service's own SQLite database.

## Topology

- Conductor/worker lease authority: G5.4 SQLite lease state and WoodLedger.
- EIS enforcement point: `conductor_wood/g57_fence_proxy.py`.
- Specialist peer: separate Python process, separate HTTP endpoint, separate SQLite database.
- Transport: MCP Streamable HTTP, protocol version 2025-03-26.
- Both processes run on the CI host but are separately deployed processes and separate persistence domains. This is not an independently operated third-party provider.

## Adversarial sequence

1. Worker A acquires token/epoch 1 with a short lease.
2. Worker A dispatches two requests through the proxy: `create_test_object` and `update_test_object`. The proxy holds both before authorization.
3. Token 1 expires. Worker B acquires token/epoch 2.
4. Worker B creates the disposable object with value `AUTHORIZED_VALUE`.
5. The delayed Worker A create and update requests resume at the proxy. The proxy validates each against current WoodLedger-backed lease state and rejects both before forwarding.
6. Worker B reads the object. It must still contain `AUTHORIZED_VALUE`, revision 1.
7. A request without fence metadata is rejected before forwarding.
8. Worker B deletes the object. A subsequent read must return `OBJECT_NOT_FOUND`.
9. Inspect the specialist database's side-effect journal: exactly `CREATE, DELETE`; no `UPDATE`; no remaining objects. Inspect WoodLedger chain and both SQLite integrity checks.

## Why this is a real side-effect test

The specialist service owns a separate SQLite database. Its create/update/delete MCP tools perform actual INSERT/UPDATE/DELETE transactions and write a separate side-effect journal. The proxy cannot fake the remote result: the test verifies the specialist's persisted object and independent operation journal after the race.

The service is disposable, bound to loopback, uses a unique random object ID, has no external integrations, and is cleaned up by the test. The only allowed write target is that single disposable object.

## Acceptance criteria

- Separate specialist MCP process negotiates Streamable HTTP and advertises create/update/get/delete tools.
- Two delayed token-1 requests reach proxy hold point.
- Token 2 takeover is recorded in lease state.
- Token-2 create succeeds at specialist service.
- Delayed token-1 create and update both return stale-fence rejection before upstream forwarding.
- Persisted remote object remains `AUTHORIZED_VALUE`, revision 1.
- Side-effect journal contains exactly CREATE and DELETE; zero UPDATE operations.
- Missing-fence update is rejected.
- Token-2 cleanup deletes the object; follow-up read confirms absence.
- WoodLedger hash chain and both SQLite integrity checks pass.
- G5.4 and G4 regression suites pass.

## Explicit nonclaims

- This is an EIS-authored disposable specialist process, not an independent commercial provider.
- Single-host CI and SQLite; no distributed proxy coordination or multi-host consensus.
- No provider-native EIS fencing; EIS proxy is the enforcement point.
- No exactly-once guarantee beyond the observed controlled scenario.
- No MCP Tasks, remote cancellation, terminal-state race, provider asynchronous continuation, or production readiness.
- EIS acceptance remains NOT_ISSUED.
