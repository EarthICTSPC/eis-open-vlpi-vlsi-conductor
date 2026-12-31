# EIS-ASYNC-PHOTONIC-MCP-FABRIC-001 — Conductor Compatibility Review

**Version:** 0.2.0  
**Status:** DRAFT — source review; no implementation or conformance claim  
**Reviewed:** 2026-12-23  
**Default-branch base:** `6ba6b4a86d539b8ea9e84a41dbcfbbf596369edd`  
**Related PR #161 head reviewed:** `d1ca1cb0473566d37af28d1369573ec104fdbb0a`

## 1. Purpose and review boundary

This review checks that the asynchronous fabric proposal complements existing EIS task, result, evidence, Conductor, and MCP interface work. The default branch alone did not contain the full in-review Conductor task foundation. PR #161's head contains additional task contracts and a public synthetic Conductor implementation, so both snapshots were inspected.

This is a source/document compatibility review. It is not a runtime test, full PR review, or conformance assessment.

## 2. Existing artifacts inspected

### Default branch snapshot

| File | Blob SHA | Role |
|---|---|---|
| `task/task-specification.yaml` | `4d6e2545bcb3e297d6022859fc56b77a4e2155a7` | Bounded Experiment A task vocabulary and evidence boundary |
| `schema/contract/contract.schema.yaml` | `0ea0da2d81aada62b2aeac496637472f96998eb2` | Physical transformation contract |
| `schema/evidence/evidence.schema.yaml` | `7b58346ccb757841ad84290d3bf0197cd4886d27` | Domain evidence, provenance, artifacts and verification |
| `schema/verification/pvr.schema.yaml` | `ae6ec6ffbe6f1f9dc27118d27d32d1a4d534686f` | Pre-physics realization gate |

### PR #161 head snapshot

| File | Blob SHA | Role |
|---|---|---|
| `architecture/agents/EIS-AGENT-TASK-RESULT-CONTRACT-001.md` | `4c5714687821d66fb0bc8a48e5d0af6bcdb80c47` | Normative agent task/result envelope and authority contract |
| `architecture/agents/schema/EIS-AGENT-TASK-001.schema.json` | `085cc7c6a1d8f5db8beb779b37bbefcd98c85afc` | Existing machine-readable EIS task schema |
| `architecture/agents/EIS-CONDUCTOR-DURABLE-FOUNDATION-001.md` | `29ce781b645420b35fcc8e4e8651a945fddaa926` | Single-host SQLite durable foundation report |
| `research/architecture/EIS-CONDUCTOR-INTERNAL-ARCHITECTURE-001.md` | `14b503654da95649aea2baa455c6b93502e62425` | Service boundaries, task/result API, orchestrator, custody, ledger and HOTL architecture |
| `research/architecture/EIS-CONDUCTOR-LIFT-LOWER-INTERFACE-CONTRACT-001.md` | `640fb58db96e5c21919fb37a1b9f2efd3e84c59c` | Typed handoff, provenance and evidence boundary |
| `conductor_wood/README.md` | `c8e143c09f1874bc2a246a16f0e4811d57451937` | Public synthetic ledger/replay reference and explicit nonclaims |
| `conductor_wood/ledger.py` | `935d8df39264a35bd73036873efe967baac054f6` | SQLite append-only hash-chained event ledger |
| `conductor_wood/orchestrator.py` | `2ddc4c4cacf9857fe6f951bb5515c4a9b7df0941` | Idempotent task intake, deterministic replay and verdict reconstruction |
| `conductor_wood/runtime.py` | `064ae36c98583a915ea16522365555b104ed61be` | Public-only deterministic evaluation |
| `conductor_wood/test_recovery.py` | `05b12ce91c556c5be9841f7d4f268e43fb745574` | Crash/replay and idempotency test cases |
| `harness/mcp_server.py` | `dd8af9bd77f53859cbb403960b2b4cafddff65d3` | Experiment A MCP adapter |
| `harness/experiment_a_service.py` | `c129fe173f0a9913ee110c738e086c2c000afdb0` | Experiment A in-memory HTTP reference service |
| `harness/transport_acceptance.py` | `aa615470b6b23b41c89be697610b64750edf0d52` | MCP transport acceptance test |

## 3. Compatibility findings

### 3.1 The canonical EIS task contract already exists

PR #161's `EIS-AGENT-TASK-RESULT-CONTRACT-001` defines the worker-independent task and result contract. It already requires stable EIS task identity, immutable contract version, objective, typed inputs, required capabilities, acceptance criteria, dependencies, assigned worker, authorization, resource budget, deadline, retry policy, priority, creator and timestamps.

It also establishes the central authority rules:
- Conductor owns canonical task lifecycle and state transitions.
- Workers are replaceable, untrusted producers.
- Worker success is not acceptance.
- Result and evidence provenance must be preserved.
- Retry, cancellation, duplicate delivery, worker loss and resource authorization belong to Conductor.
- Deterministic acceptance and human review are separate from worker self-report.

The machine-readable `EIS-AGENT-TASK-001.schema.json` is already present on PR #161. The asynchronous fabric must **not create a competing canonical EIS task envelope**.

### 3.2 Existing Conductor foundations cover part of the reliability model

PR #161 contains:
- a durable SQLite foundation with task, attempt, result, decision, side-effect and event concepts (the foundation report describes a single-host acceptance slice and enumerates unimplemented areas);
- `conductor_wood`, a public synthetic reference with a SQLite append-only hash-chained event ledger, task snapshot identity, idempotent intake, deterministic replay and machine-verdict reconstruction;
- crash-injection/replay tests for selected event boundaries.

These are meaningful foundations, but their own documentation limits their scope. `conductor_wood` is a local, public-synthetic reference, not a production distributed scheduler. The durable-foundation report lists leases/heartbeat, cancellation/timeout recovery, external side-effect execution and several production concerns as remaining work. No distributed exactly-once guarantee is inferred.

The new async service demo therefore acts as a **specialist-service endpoint** with a service-local task store. Its `service_task_id` is bound to a caller-supplied canonical `eis_task_id`; it is not a second EIS task identity or replacement Conductor ledger.

### 3.3 Existing domain evidence schemas remain authoritative

The existing physical contract schema defines physical transformation and acceptance conditions. The evidence schema records domain evidence, source provenance, tools, inputs, outcomes, limitations, artifacts and verification. The PVR schema separates pre-physics readiness from physical validation.

An asynchronous service completion must not promote any of these domain evidence states. A service can finish execution and still return insufficient, failed, blocked or inconclusive evidence.

### 3.4 MCP adapter precedent is not asynchronous conformance

The existing Experiment A MCP adapter exposes a bounded tool set. The inspected reference service keeps state in process memory and exposes synchronous operations. It does not demonstrate durable asynchronous task handles, later task status retrieval, task notifications, persistent task state, lease recovery or restart recovery.

The new SQLite demo is a separate HTTP specialist-service prototype. It demonstrates durable service-local task IDs, polling, idempotency and a selected restart-recovery path. It does not implement MCP Tasks or push notifications. It is not the EIS Conductor.

## 4. Schema disposition

The first draft of this PR briefly introduced a second generic EIS task envelope. That would overlap with the existing PR #161 task contract and schema. It has been withdrawn and replaced with:

- `schema/task/eis-specialist-service-execution.schema.json`: a sidecar binding an existing EIS task to a remote specialist service, remote task identity, remote status, notification/retrieval capability, attempts and event observations.
- `schema/evidence/eis-artifact-manifest.schema.json`: a transport/custody manifest bound to both EIS task ID and service-task ID.

These are additive service-integration records. They do not replace:
- `EIS-AGENT-TASK-001.schema.json`;
- the EIS agent result envelope;
- the canonical Conductor event ledger;
- the existing physical contract/evidence/PVR schemas.

The sidecar records remote service state; the Conductor remains responsible for mapping that state into the canonical EIS task lifecycle and deciding acceptance.

## 5. Required integration rules

1. The canonical EIS task ID comes from the EIS task contract; a service task ID is a remote handle.
2. A remote `completed` status means the remote execution ended, not that EIS acceptance passed.
3. Each service attempt is bound to the EIS task and its immutable contract version.
4. The Conductor owns canonical task-state transitions, retry policy, authorization and acceptance.
5. A service adapter's idempotency key must be scoped and mapped to the EIS task/attempt; conflicting reuse must fail closed.
6. Notifications are optional accelerators; durable retrieval/polling is the fallback.
7. Producer hashes are claims until independently recomputed by custody verification.
8. Remote event records do not replace the Conductor's append-only event ledger.
9. The async demo must remain a service-local prototype and must not become a competing verdict engine or task authority.
10. Existing HITL/HOTL and approval controls remain unchanged.

## 6. Open implementation decisions

- Exact mapping between EIS task/attempt IDs and service task/attempt IDs.
- Whether the canonical Conductor event schema needs a typed remote-task event family.
- Canonical serialization and digest scope for service sidecars and artifact manifests.
- How the artifact custody verifier fetches bytes and independently recomputes digests.
- Durable service-state retention and expiry semantics.
- How lease/heartbeat and cancellation races map into existing Conductor lifecycle states.
- Which services implement push, subscription or polling, and how capability declarations are tested.
- Which event signatures/trust registry are required for remote providers.

## 7. Disposition

**DOCUMENT COMPATIBILITY: CONDITIONALLY COMPATIBLE, WITH SCHEMA ALIGNMENT CORRECTED.**

The architecture aligns with the existing EIS task/result authority model when the new schemas are treated as service-binding and artifact-custody sidecars, not as a replacement task envelope. Existing Conductor foundations already cover important local durability, ledger, idempotency and replay concepts; the new demo must remain a remote-service prototype and be integrated through the canonical Conductor interfaces.

**Next gate:** validate the service-binding and artifact-manifest schemas against representative records, then connect the prototype through an adapter to the existing Conductor task/result contract without duplicating its ledger or verdict authority.

No production deployment, MCP Tasks conformance, provider conformance, EIS acceptance, physical validation or fabrication authority is claimed.
