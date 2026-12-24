# G5 MCP-to-Conductor End-to-End — CI Evidence

**Artifact:** EIS-MCP-TO-CONDUCTOR-E2E-001  
**Disposition:** PENDING — awaiting the G5 GitHub Actions run  
**Workflow:** `.github/workflows/eis-mcp-to-conductor-g5-e2e.yml`  
**Scope:** Public synthetic MCP Inspector modern-Tasks fixture → G4 adapter → local SQLite WoodLedger.

## Required evidence

The CI artifact must contain:

- `G5-E2E-RESULT.json` with task/service identity, protocol version, poll count, artifact digest, G4 result, retry disposition and replay integrity.
- `G5-MCP-RECEIPT.json` with the MCP request/response trace and synthetic artifact bytes.
- G4 full-suite report.
- Pinned Inspector, Node, Python, JSON Schema and source/schema SHA-256 records.
- Inspector fixture startup log.

## Result

No PASS is asserted in this committed template. The final disposition must be updated only after inspecting the completed Actions run and downloaded evidence artifact.

## Known scope boundary

The client-to-adapter transfer uses a local receipt file. No remote provider artifact URI retrieval, distributed lease/fencing, provider durability, signed custody, EIS acceptance, HOTL approval or production readiness is claimed.
