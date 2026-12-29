# EIS-TIAN-READONLY-MCP-SERVICE-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — normative interface and deployment gate  
**Role:** `eis.specialist.tian`  
**Service ID:** `eis.service.tian.readonly`  
**Endpoint ID:** `EIS-TIAN-READONLY-MCP-ENDPOINT-001`  
**Deployment status:** NOT_DEPLOYED — no endpoint URL or credentials are asserted.

## 1. Decision

Claude, Grok, Kimi and Gemini are four interchangeable producer implementations of one EIS Tian-specialist role. They must connect, when deployed, to the same versioned, read-only MCP service contract and receive the same pinned assignment and source-packet manifest.

Provider identity is execution metadata. It does not create a separate physics authority, source corpus, assignment definition or acceptance rule.

This contract defines the **read-only research context plane**. Conductor remains the sole task authority and dispatches work through the provider-specific execution path. Provider results are returned to Conductor as separate producer artifacts; they are not written back through this MCP service.

## 2. Trust and authority boundary

| Component | Authority |
|---|---|
| EIS Conductor | Assign task; bind task/attempt/provider identity; control lifecycle; preserve results; verify custody; issue machine process verdicts |
| Shared read-only Tian MCP service | Expose the approved assignment, source manifest, source artifacts and versioned interpretation boundaries |
| Claude / Grok / Kimi / Gemini | Independently produce an answer using the same read-only context |
| Independent examiner | Reproduce/challenge outputs without relying on producer conclusions |
| Human governance | Decide qualification, advancement and release |

The service MUST NOT expose repository write, issue/PR mutation, merge, deployment, billing, shell, arbitrary network fetch, arbitrary URL retrieval, source upload, assignment mutation or verdict/acceptance tools.

The MCP endpoint is not a scheduler and does not accept or persist provider answers. The provider-to-Conductor result path remains separately authenticated and attributable.

## 3. Common MCP tool surface

The initial service exposes exactly these logical read tools. Names are stable EIS identifiers; MCP wire-level tool schemas are versioned independently in the machine-readable inventory.

| Tool | Purpose | Required result |
|---|---|---|
| `eis_tian_describe_service` | Describe service/version/contract and read-only scope | Service identity, contract version, supported tools, deployment revision |
| `eis_tian_get_assignment` | Retrieve the canonical first assignment | Assignment ID/version, content digest, scope and acceptance criteria |
| `eis_tian_get_source_manifest` | Retrieve the pinned source manifest | Source IDs, immutable revisions, acquisition and custody status, digest fields |
| `eis_tian_get_source_document` | Retrieve one allowlisted source by source ID | Exact bytes or explicitly declared blocked/unavailable status, media type, size and SHA-256 |
| `eis_tian_get_operator_boundary` | Retrieve KKA physical/attention boundary | Versioned boundary document and digest |
| `eis_tian_get_output_contract` | Retrieve the required producer output structure | Versioned schema/document and digest |

All calls are read-only and deterministic for a pinned service revision. Source-document retrieval MUST accept an allowlisted source ID, never an arbitrary URL or path. If lawful source bytes are not acquired, the service returns an explicit blocked metadata record; it must not silently substitute a web page, third-party mirror or guessed file.

No write tool is included. A future write-sidecar, if ever justified, must be a separate service and security review, not an extension silently added to this endpoint.

## 4. Shared input binding

Each provider card is configured with the same:
- endpoint ID: `EIS-TIAN-READONLY-MCP-ENDPOINT-001`;
- service ID: `eis.service.tian.readonly`;
- interface contract: `EIS-TIAN-READONLY-MCP-SERVICE-001@0.1.0`;
- role: `eis.specialist.tian`;
- assignment: `EIS-TIAN-PHYSICS-TRANSCRIPTION-001` (exact version and digest supplied by Conductor);
- source manifest: `EIS-TIAN-SOURCE-PACKET-001` (exact revision and digest supplied by Conductor);
- operator boundary: `EIS-KKA-OPERATOR-BOUNDARY-001` (exact version and digest supplied by Conductor).

The endpoint URL, deployment revision, TLS identity and authentication profile remain UNKNOWN until provisioned and verified. No placeholder URL is to be treated as a connection target.

## 5. Source packet and fail-closed behavior

The current source packet is known to be partial metadata only: publisher article and supplementary-information URLs have been identified, but exact PDF/SI bytes, byte counts and SHA-256 values have not been acquired. Therefore:
- the service may expose the manifest and its explicit incomplete-custody state;
- it MUST NOT report the source packet as pinned/complete;
- it MUST NOT return publisher HTML as if it were the requested PDF/SI bytes;
- the Tian assignment MUST NOT be dispatched for physics transcription until the required source bytes are lawfully acquired, hashed and reviewed;
- all four providers must see the same source availability state.

A common endpoint does not repair missing source custody. It makes the same known limitation visible to every provider.

## 6. Provider connection profile

Each provider adapter must declare:
- provider and exact model ID/version;
- provider API/client and version;
- adapter implementation and version;
- negotiated MCP protocol revision and transport;
- endpoint ID and deployment revision;
- authentication category and read-only scope (never secret values);
- observed `tools/list` inventory and tool input schemas;
- sanitized request/response transcript;
- connection, tool-invocation and negative-permission test evidence.

All four adapters must pass the same fixture suite. Provider-specific adapters may translate transport or authentication, but MUST NOT change assignment text, source bytes, tool semantics, output schema or EIS status definitions.

## 7. Conformance gates

| Gate | Test | Pass condition |
|---|---|---|
| T-MCP-0 | Service identity | Endpoint reports the expected service and contract revision |
| T-MCP-1 | Inventory equality | All four clients observe the same six logical tools and compatible schemas |
| T-MCP-2 | Read-only enforcement | Write/mutation operations are absent and denied; arbitrary URL/path access is rejected |
| T-MCP-3 | Assignment equality | All clients retrieve byte-identical assignment content and digest |
| T-MCP-4 | Source-manifest equality | All clients retrieve byte-identical manifest content and custody status |
| T-MCP-5 | Source-byte integrity | Retrieved bytes match manifest byte count and independently recomputed SHA-256 |
| T-MCP-6 | Provider isolation | Provider outputs are separately identified and cannot overwrite another provider's result |
| T-MCP-7 | Reproducibility | Same pinned service revision and source IDs return the same content |

A tool inventory or successful health call is not physics qualification. Passing these gates demonstrates interface conformance only.

## 8. Evidence records

Conductor must preserve a distinct connection/conformance record for each provider, containing:
- provider/model/client/adapter identities and versions;
- common endpoint ID and actual endpoint deployment revision;
- protocol revision and transport;
- tool inventory/schema digest;
- assignment, source-manifest and boundary IDs, versions and digests;
- test fixture revision, results and sanitized transcript;
- timestamps, failure modes and limitations.

Each provider's eventual physics result must have a unique producer and attempt identity. Do not concatenate, average, synthesize or overwrite the four original results. Comparison belongs in a separate examiner artifact.

## 9. Deployment sequence

1. Complete lawful source acquisition and source-manifest hashing.
2. Implement and locally test the read-only MCP service against the six-tool contract.
3. Deploy one shared endpoint with TLS and least-privilege authentication.
4. Publish endpoint ID, deployment revision and authentication profile to all four cards; secrets remain in provider-managed secret storage.
5. Connect each provider adapter to that exact endpoint.
6. Run T-MCP-0 through T-MCP-7 and preserve provider-specific evidence.
7. Only after source custody and service conformance pass, dispatch the same bounded assignment independently to all four providers.
8. Commission blind independent examination and preserve disagreements.

## 10. Current implementation status

| Item | Status |
|---|---|
| Common logical contract | SPECIFIED in this document |
| Machine-readable tool inventory | SPECIFIED in companion JSON |
| Shared endpoint deployment | NOT_DEPLOYED — hosting, TLS and authentication authority not provisioned |
| Endpoint URL / TLS identity | UNKNOWN — no public endpoint is configured |
| Read-only server implementation | IMPLEMENTED — official MCP SDK 2.4.0, six tools, local stdio and Streamable HTTP entrypoints |\n| Local MCP server conformance CI | PASS — run #18, 10 tests (9 in-memory + 1 Streamable HTTP smoke) |
| Four provider connections | NOT_CONNECTED — common endpoint is not deployed |
| Source PDF/SI bytes and hashes | BLOCKED / NOT_ACQUIRED |
| Tian assignment dispatch | NOT_AUTHORIZED — source custody gate open |
| Specialist qualification | NONE |

**Implementation update:** the six-tool server is now implemented under `services/tian-readonly-mcp/`, with an official MCP SDK dependency, Streamable HTTP/stdio entrypoints, container recipe and automated client/server tests. CI evidence: run #18 passed all 10 local server conformance tests; remote deployment and provider conformance remain untested. No public endpoint, TLS/authentication deployment, provider connection, source-byte custody or physics qualification is claimed.

**EIS owns the architecture. The community supplies the expertise. Agents deliver the work. Evidence establishes the truth.**
