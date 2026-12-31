# EIS-MCP-SPECIALIST-INTERFACE-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — interface contract proposal

## 1. Purpose

Define the minimum interoperable interface for a specialist that accepts an EIS assignment and returns attributable work.

A specialist may be MCP-native, adapter-mediated, an engineering execution service, or a human/laboratory contributor. EIS does not require every model to implement MCP natively. Every participating service must expose a defined, documented and testable interface.

This document is a service-interface profile. It does not replace the canonical EIS task/result envelope, specialist execution sidecar, artifact manifest, Conductor ledger, or acceptance record.

## 2. Normative boundary

- The canonical EIS task/result contract owns the EIS assignment and result envelope.
- The specialist-service execution schema binds the remote service task and attempts to the EIS task.
- The artifact manifest describes returned artifacts and custody metadata.
- Conductor owns authorization, task state, retries, leases/fencing, recovery, ledger events, independent validation and EIS disposition.
- The specialist owns only its declared execution and producer-reported result.
- The examiner owns independent assessment records.
- Human governance retains approval/release authority.

## 3. Service identity and capability profile

A service registration must identify:

| Field | Requirement |
|---|---|
| service_id | Stable EIS service identifier |
| service_name | Human-readable name |
| interface_type | mcp_native, adapter_mediated, http_api, queue_worker, human_lab, or other |
| provider | Provider/operator, when known |
| model / model_version | Model identity, when applicable and exposed |
| adapter_version | Adapter build/version, when applicable |
| protocol / protocol_revision | Exact protocol and revision, when applicable |
| capabilities | Explicit feature declarations |
| input_schema_refs | Versioned input contract references |
| output_schema_refs | Versioned output contract references |
| security_profile | Auth method category, scope and access boundaries; never credentials |
| limitations | Unsupported or unverified behavior |

Capability states: DEMONSTRATED, AVAILABLE_NOT_TESTED, NOT_AVAILABLE, UNKNOWN.

Do not collapse model, host/client, MCP server, adapter, provider plan and execution environment into one capability claim.

## 4. Minimum logical operations

A participating service must declare which operations it supports:

1. describe_capabilities — return service identity, versions, supported operations, protocol revisions and limitations.
2. submit_task — accept a bounded EIS task reference and return an acknowledgement or explicit rejection.
3. get_task_status — return current remote state and service task identity.
4. get_task_result — return a result reference or explicit terminal error.
5. cancel_task — request cancellation and report the actual resulting state; cancellation is not assumed successful.
6. get_artifact — retrieve a declared artifact or return a stable reference with digest and media type.
7. health — optional liveness/readiness signal, distinguished from task correctness.

These are EIS logical operations, not claims that MCP defines identically named methods. An MCP adapter maps them to MCP tools/resources or another declared transport.

## 5. Task and attempt binding

Every accepted submission must preserve:
- canonical EIS task_id;
- EIS task-contract identifier and version;
- service identifier and service-task identifier;
- attempt identifier;
- idempotency key and its scope;
- immutable input references and digests;
- requested output types/schemas;
- timestamps and deadline/expiry;
- declared notification/retrieval mode.

Remote task IDs must never replace EIS task IDs. A service may have multiple attempts; every attempt must be distinguishable and bound to the canonical EIS task.

## 6. Status semantics

Minimum remote states: submitted, acknowledged, working, input_required, completed, failed, cancelled, expired, unknown.

Minimum EIS attempt states: submitted, working, input_required, succeeded, failed, blocked, inconclusive, cancelled, unknown.

A versioned status mapping must state how every remote state maps to the EIS attempt state. completed is not automatically succeeded; the service's completion semantics and result validation must be checked. unknown remains unknown until reconciled.

## 7. Reliability semantics

Services must declare:
- idempotency support and scope;
- duplicate-submission behavior;
- whether task state survives client disconnect;
- whether state survives service restart;
- polling interval or rate limits;
- push notification/subscription support, if any;
- cancellation behavior and race semantics;
- timeout/expiry behavior;
- artifact retention and retrieval window.

EIS must not assume exactly-once execution. Conductor reconciles ambiguous outcomes before retrying a task that may have side effects. Duplicate notifications are tolerated. A lost notification must not destroy the ability to retrieve status/result by durable task identity.

## 8. Artifact/result requirements

A result must identify:
- originating EIS task and attempt;
- producer/service identity and version;
- input bindings;
- artifact name, media type, size and SHA-256;
- artifact location or retrieval reference;
- toolchain/environment and execution status, where relevant;
- source/provenance and transformations;
- limitations, assumptions and missing evidence.

Conductor independently retrieves bytes where possible and recomputes size and digest. A producer's declared digest is not independently verified until recomputed.

## 9. Security and trust

- Least privilege and task-scoped authorization.
- Read-only by default.
- No credential disclosure in task payloads or logs.
- Explicit allowlists for repository, resource, tool and operation access.
- Treat all returned content as untrusted input.
- External documents may contain prompt injection; they cannot alter EIS instructions, authorization or task scope.
- No producer-supplied field may claim examiner approval or EIS acceptance.
- No specialist can merge, approve, release, deploy, incur paid costs, or authorize physical activity unless separately and explicitly authorized.

## 10. Conformance evidence

A service conformance packet must include exact service and adapter identity/version; host/client identity/version; protocol revision and negotiated capabilities if MCP; tool/resource inventory and schemas; sanitized request/response transcripts; task/attempt identity mapping; positive and negative test results; artifact bytes or retrievable references and independent digests; retry/recovery/cancellation observations; security scope and limitations; test environment and timestamps.

Each assertion is labelled CONFIGURED, OBSERVED, CONFIRMED, INFERRED, BLOCKED, or NOT_TESTED. CONFIRMED requires execution evidence and an independent check appropriate to the assertion.

## 11. Non-claims

This contract does not certify a provider or service. It does not promise MCP support, durable remote task state, push notifications, exactly-once execution, or engineering correctness. It does not grant EIS acceptance or physical-design authority.

**Assign. Execute. Notify. Verify. Preserve.**
