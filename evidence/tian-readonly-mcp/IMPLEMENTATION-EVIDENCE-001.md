# EIS-TIAN-READONLY-MCP-IMPLEMENTATION-EVIDENCE-001

**Earth ICT, SPC (EIS)**  
**Status:** PARTIAL — server implementation committed; local Streamable HTTP CI smoke passed; expanded six-tool suite pending; endpoint not deployed.  
**Date:** 2026-12-29  
**PR:** #162 — open, draft, unmerged.

## 1. Implementation

The service is implemented at `services/tian-readonly-mcp/server.py` using the official MCP Python SDK pinned to `mcp==2.4.0`.

It exposes exactly six read-only tools:
1. `eis_tian_describe_service`
2. `eis_tian_get_assignment`
3. `eis_tian_get_source_manifest`
4. `eis_tian_get_source_document`
5. `eis_tian_get_operator_boundary`
6. `eis_tian_get_output_contract`

The service supports stdio for local host execution and Streamable HTTP for remote deployment. The container recipe runs as a non-root user. The service reads only fixed, code-allowlisted repository paths and has no arbitrary path/URL retrieval, repository write, provider-result ingestion, task-dispatch, shell, or acceptance tool.

## 2. Source custody behavior

The source manifest currently reports `PARTIAL_METADATA_ONLY_BYTES_NOT_ACQUIRED`. Each of the four allowlisted source IDs returns `BLOCKED_BYTES_NOT_ACQUIRED`, null bytes/hash and `dispatch_allowed=false`. The server does not download URLs, substitute publisher HTML, reconstruct SI files or infer source hashes.

## 3. Machine-readable contracts

- Common service contract: `docs/architecture/EIS-TIAN-READONLY-MCP-SERVICE-001.md`
- Inventory schema and fixture: `schema/mcp/eis-tian-readonly-mcp-tool-inventory.schema.json`, `examples/mcp/eis-tian-readonly-mcp-tool-inventory.example.json`
- Six tool input/output schemas: `schema/mcp/tools/`
- Provider output contract: `docs/specialists/EIS-TIAN-PHYSICS-TRANSCRIPTION-OUTPUT-CONTRACT-001.json`

The tests validate tool discovery, all six calls, exact content SHA-256 and byte counts, output schemas, inventory schema references, source-ID allowlisting, read-only surface and fail-closed custody behavior. A separate test starts a real local Streamable HTTP server process and connects using the official SDK client.

## 4. CI evidence and its limit

Two GitHub Actions runs are preserved:

- **Run #12** [52584238642](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/52584238642), on earlier PR head `04a0937af8337e9124960c09355566f3fd701671`, completed SUCCESS but executed only one Streamable HTTP smoke test. The in-memory test module was incomplete at that commit. This is historical partial evidence only.
- **Run #18** [52584687559](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/52584687559), on PR head `1cd0e4048c9a213d4bcb4b3e01a9b0056fb0953b`, completed SUCCESS. The job log confirms **10 tests passed, 0 failures** under CPython 3.13.18 with official MCP SDK 2.4.0 and jsonschema 4.25.1.

Run #18 exercised:
- Streamable HTTP subprocess startup, MCP client connection, six-tool discovery and a service tool call;
- all six tools through the official in-memory MCP client;
- output-schema validation, inventory and all tool-schema references;
- exact byte counts and SHA-256 recomputation for assignment, operator boundary, source manifest and output contract;
- four allowlisted source IDs returning explicit blocked metadata;
- rejection of an arbitrary URL supplied as a source ID;
- read-only authority and absence of mutation/acceptance tools.

**CI verdict:** `LOCAL_MCP_SERVER_CONFORMANCE_TESTS_PASS` for the tested implementation revision. This is server-side MCP/tool conformance evidence, not remote deployment, provider interoperability, source custody or physics qualification.

## 5. Deployment and provider status

| Gate | Status |
|---|---|
| MCP server implementation | IMPLEMENTED |
| Streamable HTTP local smoke | PASS |
| Full in-memory six-tool/schema suite | PASS — 9 in-memory tests; 10 total including HTTP smoke |
| Container packaging | IMPLEMENTED |
| Public/shared endpoint | NOT_DEPLOYED |
| TLS and authentication | NOT_CONFIGURED |
| Hosting platform/account/region | NOT_SELECTED |
| Four provider connections | NOT_CONNECTED |
| Tian source bytes/hashes/licence review | BLOCKED |
| Physics assignment dispatch | BLOCKED |
| Specialist qualification | NONE |

No hosting platform, deployment account, domain, TLS identity, identity provider, secret store or deployment credentials are configured in this execution. Public deployment must not proceed unauthenticated. The container is a deployable artifact, not a live endpoint.

## 6. Next evidence gate

1. Obtain a fresh CI execution of the expanded full test suite.
2. Select and authorize one hosting platform and deployment identity.
3. Deploy one shared endpoint behind TLS and authentication.
4. Capture actual endpoint revision, identity configuration, health/tool inventory and negative-permission tests.
5. Connect each provider to the same endpoint and run identical conformance fixtures.
6. Keep physics assignment dispatch blocked until source bytes are lawfully acquired, hashed and licence-reviewed.

**This record does not establish provider interoperability, public endpoint availability, source custody, physics correctness, specialist qualification or EIS acceptance.**
