# EIS Conductor Design Lineage: MCP, Durable Execution, and Lean

**Purpose:** identify reusable prior art and the boundaries EIS must preserve.  
**Status:** research note for EIS-CONDUCTOR-LEASE-RECOVERY-001.

## Executive conclusion

EIS should compose established ideas rather than implement another protocol or theorem-prover runtime:

1. MCP is the interoperability and task-observation surface.
2. A durable execution engine owns authoritative task state, leases, attempts, recovery, event history, and retry policy.
3. Lean provides formal proof and executable verification of contracts; Lean's own language server is also a useful process-supervision precedent.
4. EIS Conductor remains the policy/authority boundary that binds these pieces together.

## Prior art and what to reuse

### MCP Tasks extension

The MCP Tasks extension defines a durable task handle, task status, polling via `tasks/get`, updates, and cancellation via `tasks/cancel`. It requires the server to durably create a task before returning its handle. Cancellation is cooperative: an acknowledgement records receipt of intent, not proof that external execution has stopped. The extension also separates task observation from task updates.

**Reuse:** stable task identity, externally observable lifecycle states, poll interval guidance, explicit cancellation request/ack boundary, capability negotiation.

**Do not delegate to MCP:** EIS authorization, budget enforcement, worker fencing, evaluator authority, retry decisions, or canonical state. MCP task state is a protocol-facing representation, not a substitute for EIS's durable authority.

Sources:
- https://tasks.extensions.modelcontextprotocol.io/specification/2026-07-28/tasks
- https://modelcontextprotocol.github.io/ext-tasks/seps/2663-tasks.html

### Temporal durable execution

Temporal separates a logical Activity Execution from individual Activity Task attempts. Heartbeat timeouts detect lost workers; retries are governed by explicit policy. Event History records workflow progress so a replacement worker can replay recorded state. Its documentation also makes clear that cancellation is delivered cooperatively and can interact with heartbeat behavior.

**Reuse:** stable logical execution ID distinct from attempt ID; heartbeat timeout; explicit retry policy; append-only event history; replay rather than reconstructing state from worker claims; distinguish transient, permanent, and business-negative outcomes.

**Do not copy blindly:** Temporal is a mature distributed service with its own persistence, matching, and operational model. EIS's current SQLite work is a single-host experiment, not a Temporal-equivalent service.

Sources:
- https://docs.temporal.io/durable-execution
- https://docs.temporal.io/activity-execution
- https://docs.temporal.io/encyclopedia/event-history

### Lean 4 language server

Lean's language server uses a watchdog process to coordinate per-file worker processes. The watchdog retains enough file state to restart workers and isolate failures. Lean's file workers support cancellable requests and interrupt/restart elaboration when document changes invalidate work.

**Reuse:** supervisor/worker separation; process isolation; worker restart boundaries; cancellable requests; keep authoritative coordination state outside the worker process.

**Important distinction:** Lean's watchdog is a language-server architecture, not a general durable workflow engine. It is precedent for process supervision, not a complete model for EIS task leases, budgets, side effects, or event replay.

Sources:
- https://github.com/leanprover/lean4/blob/master/src/Lean/Server/README.md
- https://lean-lang.org/doc/api/Lean/Server/Watchdog.html
- https://lean-lang.org/doc/api/Lean/Server/FileWorker.html

### Lake and Mathlib build infrastructure

Lean projects pin Lean and Mathlib revisions together. Mathlib's cache documentation explains how build artifacts can be reused while preserving the distinction between cacheable dependencies and project-specific commits.

**Reuse:** exact toolchain and dependency pinning; content-addressed build artifacts; CI known-answer checks; cache as an optimization, never as proof of correctness.

Sources:
- https://academy.lean4.dev/language/projects/lake
- https://github.com/leanprover-community/mathlib4/blob/master/Cache/README.md

## EIS-specific design boundary

| Concern | Owner | Worker/MCP role |
|---|---|---|
| Task identity and canonical state | EIS Conductor | Read/return identifiers |
| Lease expiry and fencing | EIS Conductor | Hold and present generation |
| Heartbeat | EIS Conductor validates | Worker reports liveness/progress |
| Cancellation | EIS Conductor records intent and outcome | Worker cooperates and acknowledges |
| Retry/recovery policy | EIS Conductor | Never self-requeue |
| Result evidence | EIS Conductor records immutable payload/digest | Worker submits result |
| Acceptance decision | Authorized evaluator / deterministic gate | Worker cannot self-accept |
| Protocol interoperability | MCP adapter | Transport, task handles, polling, notifications |
| Mathematical contract proof | Lean | Prove formal properties; no runtime authority implied |

## Sequencing recommendation

1. Finish lease/heartbeat/cancellation and actual process-crash failure injection.
2. Add deterministic event replay and projection consistency checks.
3. Add transactional outbox plus downstream idempotency/reconciliation tests.
4. Formalize selected invariants in Lean where the contract is mathematical and stable; keep runtime transition tests in Python/SQLite.
5. Only then connect MCP worker adapters, mapping MCP task identifiers and cancellation requests onto Conductor-owned records.

This is the shoulder-standing principle: reuse MCP's protocol vocabulary, Temporal's durable-execution concepts, Lean's watchdog/process isolation, and Mathlib's reproducible proof/build discipline—without letting any one layer silently take over another layer's authority.
