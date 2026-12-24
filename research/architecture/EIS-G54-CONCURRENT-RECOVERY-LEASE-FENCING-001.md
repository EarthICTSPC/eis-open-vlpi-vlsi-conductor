# EIS-G54-CONCURRENT-RECOVERY-LEASE-FENCING-001

**Gate:** G5.4 — concurrent recovery, lease ownership and fencing  
**Status:** Implementation / CI evidence pending  
**Base:** G5.3 PR #167  
**Scope:** Two competing Conductor workers, persistent SQLite lease state, monotonic fencing tokens, and a synthetic downstream receiver that enforces the fence and idempotency key.

## Objective

Extend G5.3 sequential process-restart recovery with adversarial contention. Establish that only one worker owns a live task lease, expired ownership cannot authorize side effects, fencing tokens increase on takeover, and repeated create attempts do not create duplicate remote tasks when the receiver enforces the supplied idempotency key.

## Contract and scenarios

1. Two separate OS worker processes race to acquire the same task lease. SQLite write serialization ensures exactly one receives ACQUIRED; the other receives LEASE_HELD.
2. The lease owner may renew only while its owner/token pair remains current and unexpired.
3. After expiry, a competing worker takes over with a strictly greater fencing token.
4. The old worker's stale token is rejected by the synthetic receiver. Stale renewal and release are also rejected.
5. Repeated create with the same task/idempotency key returns the existing remote task. The receiver stores one remote task only.
6. The ledger hash chain verifies after the contention and recovery scenarios.

## Evidence model

Lease transitions and accepted synthetic remote creation are appended to the existing WoodLedger hash chain in the same SQLite transaction as their state changes. Lease state, monotonic token counter and receiver-side task record are durable across fresh database connections.

## Explicit nonclaims

This is a deterministic, single-host SQLite concurrency test and a synthetic receiver that explicitly enforces fencing and idempotency. It does not prove a production MCP provider honors fencing tokens, provider-side idempotency, exactly-once external execution, multi-host consensus, clock synchronization, network partition behavior, distributed database correctness, signed evidence, external anchoring, EIS acceptance or HOTL approval. A local lease check alone cannot fence a network request already in flight; real downstream enforcement is required.

## Acceptance criteria

- Exactly one winner in simultaneous competing lease acquisition.
- Fencing tokens are monotonically increasing across expiry and takeover.
- Expired/stale worker cannot renew, release or create through the fenced receiver.
- Current owner can renew.
- Duplicate same-key create returns the same remote task ID; one receiver-side task exists.
- Ledger hash chain verifies.
- G4 regression remains green.
- EIS acceptance remains NOT_ISSUED.
