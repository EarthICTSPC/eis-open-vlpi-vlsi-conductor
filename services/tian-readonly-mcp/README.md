# EIS-TIAN-READONLY-MCP-IMPLEMENTATION-001

**Status:** IMPLEMENTED LOCALLY / 10-TEST CI PASS / NOT DEPLOYED  
**Service:** `eis.service.tian.readonly`  
**Endpoint ID:** `EIS-TIAN-READONLY-MCP-ENDPOINT-001`

## What is implemented

A real MCP server using the official MCP Python SDK 2.x and Streamable HTTP transport, with the six tools defined by `EIS-TIAN-READONLY-MCP-SERVICE-001`:

1. `eis_tian_describe_service`
2. `eis_tian_get_assignment`
3. `eis_tian_get_source_manifest`
4. `eis_tian_get_source_document`
5. `eis_tian_get_operator_boundary`
6. `eis_tian_get_output_contract`

The source-document tool accepts only the four enumerated source IDs. The current manifest says source bytes have not been acquired, so the tool returns explicit blocked metadata and no PDF bytes. It does not fetch a URL or substitute publisher HTML.

All tools are read-only. There are no repository-write, source-upload, arbitrary-fetch, task-dispatch, result-ingestion or acceptance tools.

## Run locally

Python 3.11+:

```bash
python -m pip install -r services/tian-readonly-mcp/requirements.txt
python services/tian-readonly-mcp/server.py --transport streamable-http --host 127.0.0.1 --port 8000
```

MCP endpoint: `http://127.0.0.1:8000/mcp`

For local stdio clients:

```bash
python services/tian-readonly-mcp/server.py
```

## Test

```bash
python -m pip install -r services/tian-readonly-mcp/requirements-dev.txt
python -m unittest discover -s tests/tian_readonly_mcp -v
```

Tests use the official SDK's in-memory MCP client/server transport and a separate Streamable HTTP subprocess smoke test. They exercise discovery and all six tools, validate responses against the published JSON schemas, verify the six inventory references resolve, check that no write tools are advertised, confirm source custody remains fail-closed, reject arbitrary source IDs, and independently recompute content hashes.

## Container build

```bash
docker build -f services/tian-readonly-mcp/Dockerfile -t eis-tian-readonly-mcp:0.1.0 .
docker run --rm -p 8000:8000 eis-tian-readonly-mcp:0.1.0
```

The container listens on `0.0.0.0:8000` internally. Do not expose it publicly without TLS termination, authentication/authorization, network policy, and host/DNS controls. The server itself is deliberately not configured with a public bearer token or cloud identity because no hosting platform or secret authority has been provisioned.

## Deployment blockers

- No hosting platform/account/region or deployment authorization is configured.
- No DNS name, TLS certificate, identity provider, OAuth/resource-server configuration, or secret store is configured.
- No deployment credentials or CI environment secrets have been provided.
- The exact publisher PDF/SI bytes and hashes remain unacquired; provider physics assignment dispatch remains blocked.

Therefore this commit creates a deployable container and server, **not a live shared endpoint**. Do not mark the inventory DEPLOYED or connect providers until the deployment and security gates have evidence.

## Security boundary

The service reads only fixed repository-relative paths and has no caller-supplied path, URL, shell, repository mutation, result write, or acceptance operation. A public deployment must be protected by an authenticated reverse proxy or platform identity layer; do not rely on network obscurity.

## Conformance scope

GitHub Actions run [52584687559](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/52584687559) passed all 10 tests: nine in-memory MCP/tool/schema tests plus one local Streamable HTTP subprocess smoke test. This establishes local server conformance for the tested commit, not remote TLS/authentication, provider interoperability, public availability, or specialist physics qualification.
