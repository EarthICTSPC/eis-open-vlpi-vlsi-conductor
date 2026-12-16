# EIS-CONDUCTOR-LEASE-RECOVERY-001

**Status:** EXPERIMENTAL IMPLEMENTATION — awaiting CI acceptance  
**Version:** 0.1.0  
**Runtime:** Python standard library + SQLite WAL  
**Base:** EIS-CONDUCTOR-DURABLE-FOUNDATION-001

## Purpose

Add durable lease expiry, heartbeat renewal, fencing generations, cooperative cancellation, and explicit expiry recovery to the single-host Conductor foundation. This slice does not dispatch workers or connect MCP.

## Authority and state rules

- Task ID identifies logical work; attempt ID identifies one execution attempt.
- Each lease receives a monotonically increasing generation scoped to its task. Worker writes through the recovery API must carry the matching generation.
- Heartbeats renew only an ACTIVE lease before expiry.
- Expired, cancelled, or superseded attempts cannot publish results through the fenced result API.
- Cancellation request and worker acknowledgement are separate durable transitions. If cancellation commits first, result delivery is rejected. If result receipt commits first, cancellation is rejected as too late.
- Recovery marks expired leases and preserves attempt history. It does not automatically retry or dispatch.
- An injected clock makes timeout tests deterministic.

## Acceptance

The workflow runs the original eight foundation tests plus seven tests for fencing, heartbeat renewal, cancellation, cancellation/result race, database reopen after expiry, transaction rollback under injected failure, and duplicate-result behavior.

## Non-claims and boundaries

- Single-host SQLite only; no multi-host consensus or distributed fencing authority.
- The new LeaseRecoveryConductor fenced API is the worker-facing API for this experiment. Legacy DurableConductor methods remain for compatibility with the original foundation and must not be exposed directly to untrusted workers.
- Heartbeat is liveness evidence, not proof of useful progress.
- Cancellation is cooperative; it cannot guarantee termination of external work already in flight.
- Expiry does not prove an old worker stopped. Fencing rejects its later Conductor writes, but external systems need independent idempotency/fencing or reconciliation.
- No automatic retry, event replay, transactional outbox, downstream deduplication, authentication, or production qualification is claimed.

## Design lineage

This slice borrows established patterns: MCP Tasks for interoperable task/cancellation semantics; Temporal for separating logical execution from attempts, heartbeat timeouts and durable history; Lean's language server for watchdog supervision and worker-process isolation. EIS retains its own authoritative state and acceptance policy.
