# EIS Tian-specialist provider card — Gemini

**Service ID:** `eis.specialist.tian.gemini`  
**Provider:** Google  
**Status:** PROVIDER INTEGRATION DOCUMENTED; EIS SERVICE NOT REGISTERED / NOT TESTED  
**Capability profile:** `examples/mcp/eis-tian-specialist-gemini-capability-profile.example.json`

## Intended integration path

Gemini API Managed Agents / Interactions API remote MCP integration; Gemini CLI is an alternative MCP client.

Provider reference: https://blog.google/innovation-and-ai/technology/developers-tools/expanding-managed-agents-gemini-api/

Prefer the documented Managed Agents remote MCP path for a hosted service; Gemini CLI can be used as a local client conformance path.

## EIS role

This card implements the common role `eis.specialist.tian`; it does not create a provider-specific physics definition. It must follow:

- `docs/specialists/EIS-TIAN-SPECIALIST-001.md`
- `docs/specialists/assignments/EIS-TIAN-PHYSICS-TRANSCRIPTION-001.md`
- `docs/architecture/EIS-KKA-OPERATOR-BOUNDARY-001.md`

## Initial permitted task scope

- Read the pinned, publisher-sourced Tian 2025 and Tian 2023 packet.
- Transcribe the specified equations and cite exact source locations.
- Classify established physics, known device principles and architectural combinations.
- Return explicit assumptions, UNKNOWNs, limitations and reproducible artifacts.
- Read only the allowlisted EIS assignment/contract/source-manifest paths.

## Prohibited actions

- No repository writes or pull-request changes during qualification.
- No self-acceptance, self-qualification or verdict override.
- No invented supplementary content, equations, port mappings, device parameters or measurements.
- No exact SoftMax-equivalence claim absent a separately supported contract.
- No Lean, PTC graph, KKA tensor or layout work in this first assignment.
- No credentials in prompts, source files, output artifacts or logs.

## Required tool/service surface

The eventual EIS adapter must expose the common operations from the specialist capability-profile schema:

`describe_capabilities`, `submit_task`, `get_task_status`, `get_task_result`, `cancel_task`, `get_artifact`.

All operation states remain `UNKNOWN` until observed against a deployed endpoint. Provider MCP support is not proof that the EIS service operations exist.

## Qualification and evidence

The service must identify exact provider/model/model-version, adapter version, protocol revision, tool inventory, timestamps, source hashes, execution transcript and artifact hashes. Conductor must independently verify artifact bytes and provenance. The independent examiner must receive the same source packet and task but not the producer's conclusions.

**Current card disposition:** `AVAILABLE_NOT_TESTED` for provider-documented MCP client/tool integration only; EIS task operations and qualification remain `UNKNOWN`.

## Shared read-only MCP endpoint binding (EIS-TIAN-READONLY-MCP-SERVICE-001)

This provider card is bound to the one common EIS Tian research-context service:

- **Service ID:** `eis.service.tian.readonly`
- **Endpoint ID:** `EIS-TIAN-READONLY-MCP-ENDPOINT-001`
- **Contract:** `docs/architecture/EIS-TIAN-READONLY-MCP-SERVICE-001.md` version `0.1.0`
- **Tool inventory fixture:** `examples/mcp/eis-tian-readonly-mcp-tool-inventory.example.json`

The endpoint is currently **NOT_DEPLOYED**. Its URL, TLS identity and deployment revision are UNKNOWN. This card does not invent or imply a connection URL. When deployed, this provider MUST connect to the same endpoint ID and observe the same six read-only tools, assignment digest, source-manifest digest and operator-boundary digest as the other three providers.

The six tools are `eis_tian_describe_service`, `eis_tian_get_assignment`, `eis_tian_get_source_manifest`, `eis_tian_get_source_document`, `eis_tian_get_operator_boundary` and `eis_tian_get_output_contract`. They provide read-only context only. Provider results are returned separately to Conductor; the shared service accepts no provider writes and exposes no repository mutation or EIS acceptance capability.

**Connection status:** `NOT_CONNECTED`. **Qualification:** NONE. Source PDF/SI bytes and hashes remain unacquired, so the first physics assignment remains blocked.
