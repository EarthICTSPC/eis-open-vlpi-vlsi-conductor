# EIS-ASYNC-PHOTONIC-MCP-FABRIC-001 — Conductor Compatibility Review

**Version:** 0.1.0  
**Status:** DRAFT — source review; no implementation or conformance claim  
**Reviewed against:** repository main at `6ba6b4a86d539b8ea9e84a41dbcfbbf596369edd`  
**Architecture draft:** `250977f999f37f84d79288f1b166e7fd1e63b4a6`

## 1. Review scope

This review compares the asynchronous fabric proposal with the task, contract, evidence, verification, and MCP harness artifacts present on the repository default branch at the pinned base commit. It is a document/source compatibility review, not a runtime test and not a review of every open PR branch.

Files inspected:

| File | Blob SHA | Relevance |
|---|---|---|
| `task/task-specification.yaml` | `4d6e2545bcb3e297d6022859fc56b77a4e2155a7` | Existing bounded Experiment A task vocabulary and evidence boundary |
| `schema/contract/contract.schema.yaml` | `0ea0da2d81aada62b2aeac496637472f96998eb2` | Physical transformation contract |
| `schema/evidence/evidence.schema.yaml` | `7b58346ccb757841ad84290d3bf0197cd4886d27` | Evidence/provenance/artifact record |
| `schema/verification/pvr.schema.yaml` | `ae6ec6ffbe6f1f9dc27118d27d32d1a4d534686f` | Physical realization verification gate |
| `harness/experiment_a_service.py` | `c129fe173f0a9913ee110c738e086c2c000afdb0` | Reference HTTP service |
| `harness/mcp_server.py` | `dd8af9bd77f53859cbb403960b2b4cafddff65d3` | MCP adapter for Experiment A |
| `harness/transport_acceptance.py` | `aa615470b6b23b41c89be697610b64750edf0d52` | MCP transport acceptance test |
| `harness/README.md` | `e9645a338c2a3fd0b1ccb9695480ebec1fa3d8fc` | Harness boundaries and deployment note |

## 2. Findings

### 2.1 Compatible concepts

- The existing task specification already defines a bounded task vocabulary and explicitly separates computational evidence from physical validation, fabrication, and BIST.
- The physical contract schema defines transformation inputs, outputs, acceptance conditions, and minimum evidence policy. The new asynchronous task envelope should reference a contract; it must not replace or redefine physical acceptance conditions.
- The evidence schema already records artifact identity, source provenance, toolchain, inputs, outcomes, limitations, artifact paths and SHA-256 digests, plus verification metadata.
- The PVR schema already distinguishes pre-physics readiness from physical validation and fabrication. An asynchronous service completion must not promote PVR or physical evidence status.
- The existing MCP server exposes a bounded set of tools and is an appropriate precedent for an MCP-facing adapter. The architecture's adapter-mediated service class is consistent with this pattern.

### 2.2 Important current limitation

The existing Experiment A MCP adapter is a synchronous tool interface over an in-memory `ExperimentState`. The reference HTTP service also keeps states, transitions, observations, contracts and compositions in process memory. The inspected implementation does not expose a durable asynchronous task handle, task status retrieval, notification subscription, persistent task ledger, lease/heartbeat recovery, or restart recovery.

Therefore:
- Existing MCP tool exposure is **not** evidence that the service conforms to the proposed asynchronous fabric.
- Experiment A's task vocabulary is a bounded domain task interface, not a general EIS orchestration/task lifecycle contract.
- A future asynchronous adapter or Conductor worker must add durable lifecycle and artifact custody without silently changing Experiment A's public task semantics.
- No asynchronous implementation or protocol support is claimed by this review.

### 2.3 Additive schema strategy

The new task envelope and artifact manifest schemas are additive orchestration/custody contracts.

They:
- reference existing physical contract and evidence records;
- distinguish operational task status from engineering evidence disposition;
- identify exact inputs, service identity, idempotency scope, event history and output artifacts;
- preserve source hashes and tool/environment details;
- leave domain-specific acceptance to existing contract, evidence, PVR, Lean, DRC/LVS, extraction, simulation and human-review gates.

They do not modify the existing contract, evidence, PVR, or Experiment A schemas.

## 3. Required integration rules

1. `task_id` identifies orchestration work; it is not a physical artifact or proof identifier.
2. A task's `completed` operational status means execution ended and outputs were returned. It does not mean the engineering result is accepted.
3. Artifact digests must be verified by the receiver; a producer-provided hash is a claim until recomputed.
4. The task envelope binds inputs and outputs to exact revisions/digests. Existing evidence records remain the domain evidence record.
5. Conductor must reconcile ambiguous remote outcomes before retrying non-idempotent work.
6. MCP support is a capability of a service/adapter, not an assumed property of the underlying model.
7. Notifications are an optimization; later retrieval/polling is the recovery path.
8. Existing human approval and evidence authority are unchanged.

## 4. Open questions before implementation

- Which existing Conductor ledger/event format is authoritative for task lifecycle, and what is its exact current source revision?
- Should the EIS task envelope use an existing ledger event schema rather than define a parallel event list?
- What canonical JSON serialization and digest scope will be required for task contracts, event records and manifests?
- Which storage backend will provide durable task state and artifact retention?
- How will remote task IDs, EIS task IDs, retries and idempotency keys be mapped?
- Which notification mechanisms are implemented and tested by each service?
- How are expiry, lease renewal, cancellation races and unknown worker outcomes represented?
- Which fields must be signed, and what identity/trust registry governs signatures?

These are implementation design gates. Do not infer answers from the current schemas.

## 5. Disposition

**DOCUMENT COMPATIBILITY: CONDITIONALLY COMPATIBLE.**

The proposed architecture is consistent with the current repository's contract/evidence separation and MCP adapter precedent. The repository's current Experiment A harness is synchronous and in-memory, so it does not yet implement the proposed asynchronous task lifecycle. The new schemas are additive and explicitly preserve existing domain contracts.

**Next gate:** review the task/artifact schemas and map them to the authoritative Conductor ledger/event implementation before writing an asynchronous worker or MCP Tasks adapter.

No service conformance, durable execution, notification, recovery, physical validation, EIS acceptance, or human approval is claimed.
