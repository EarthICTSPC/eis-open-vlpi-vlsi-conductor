# EIS-MCP-SPECIALIST-SERVICE-REGISTRY-SNAPSHOT-001

Snapshot date: 2026-12-24  
Status: PARTIAL_RESEARCH_SNAPSHOT; not a complete registry crawl.  
Verification authority: never. No model or registry listing has EIS acceptance authority.

## Why this is a snapshot

The official MCP Registry is a public metadata repository and currently describes itself as preview. Its API publishes server metadata and remote endpoint configuration; it does not certify uptime, protocol behavior, Tasks support, recovery ownership, idempotency, or EIS fence semantics. Registry metadata must not be treated as test evidence.

Official references:
- Registry overview: https://modelcontextprotocol.io/registry/about
- Official Registry API: https://github.com/modelcontextprotocol/registry/blob/main/docs/reference/api/official-registry-api.md
- Remote server metadata: https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/remote-servers.mdx

The current snapshot is a small candidate record, not a claim to have enumerated hundreds of services. The public Registry API supports paginated listing and filtering; a future full inventory should preserve cursor/page provenance and snapshot hashes.

## Candidate record

| Field | AWS Knowledge MCP |
|---|---|
| Server / provider | AWS Knowledge MCP |
| Endpoint | https://knowledge-mcp.global.api.aws |
| MCP layer | hosted_server |
| Transport | streamable_http |
| Authentication | none documented; rate limits apply |
| Specialist function | AWS documentation search/read |
| Tasks support | NOT_TESTED |
| Recovery owner | unknown |
| Idempotency enforcement | unknown |
| Fence support | proxy_only (EIS proxy under test); provider_native unknown |
| Snapshot date | 2026-12-24 |
| Verification status | TESTED_PASS for Streamable HTTP handshake, tools/list, read-only search, proxy fence race; see exact artifact below |
| Evidence artifact | GitHub Actions run 51644086026; artifact ID 17791786525; ZIP SHA-256 cf5f24d7396c52a5fca883bfc1230aeb975589f3676d2eb8cc2366ec4a0af61e |
| Authority | never |

Vendor source: https://awslabs.github.io/mcp/servers/aws-knowledge-mcp-server

## Verified behavior and scope\n\nG5.6 tested the vendor-hosted endpoint at the recorded snapshot: protocol 2025-03-26, server name `AWSKnowledgeMCP` version `1.0.0`, five advertised AWS documentation/knowledge tools, and a successful read-only `aws___search_documentation` call through the EIS proxy. The proxy forwarded one token-2 request and rejected a delayed token-1 request carrying the same valid idempotency key; a request missing fence metadata was also rejected. The test artifact is the evidence for these behaviors, not the registry metadata.\n\nThe official MCP Registry API was reviewed for schema and pagination rules, but this document is not a complete live API crawl. AWS vendor documentation names Smithery and Cursor as registry/marketplace listings; an official MCP Registry listing for this endpoint was not confirmed in this snapshot.\n\n## Verification vocabulary

- `NOT_TESTED`: no executable test evidence.
- `TESTED_PASS`: a specific behavior passed; must name the exact artifact and commit.
- `TESTED_FAIL`: a specific behavior failed; preserve failure evidence.
- `NOT_APPLICABLE`: the capability is outside the server's advertised surface.
- `UNKNOWN`: source material does not establish the value.

Every registry row must keep discovery metadata separate from executable evidence. An advertised Tasks extension is not `TESTED_PASS`. A successful tools/list is not proof of remote task recovery. A successful G5.6 proxy test is not proof that the provider itself enforces EIS fencing.

## Required fields for future rows

`server_name`, `provider`, `endpoint`, `mcp_layer`, `transport`, `tasks_support`, `recovery_owner`, `idempotency_enforcement`, `fence_support`, `snapshot_date`, `verification_status`, `artifact_ref`, `authority`.

The `authority` field is invariantly `never`. A validator should enforce it.
