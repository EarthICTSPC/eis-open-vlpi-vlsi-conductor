# EIS MCP Inspector G1 — Fixture Smoke Evidence

**Artifact:** EIS-MCP-INTEROPERABILITY-TEST-001  
**Gate:** G1 — Inspector modern-Tasks fixture smoke  
**Disposition:** **PASS**  
**Run date:** 2026-12-23 (GitHub Actions timestamps: 2026-12-24 UTC)  
**Status boundary:** G1 fixture startup and protocol discovery only; no EIS adapter or task execution tested.

## Pinned test inputs

| Item | Value |
|---|---|
| MCP Inspector release | 2.20.0 |
| Inspector repository | https://github.com/modelcontextprotocol/inspector |
| Inspector commit | `635d44578c626287ecc31344199f28aaa1372c36` |
| Fixture | `test-servers/configs/tasks-modern-http.json` |
| Fixture SHA-256 | `a25bb3757a094927cd8edae81ac6b87ddedbce525d3d84a860e2ef7ef52ac3f2` |
| Runtime | Node v24.22.1; npm 11.19.1 |
| Transport | Streamable HTTP at `http://127.0.0.1:3222/mcp` |
| Protocol revision | `2026-07-28` |
| Tasks extension | `io.modelcontextprotocol/tasks` |
| EIS tested commit | `f045f474bfed60a769ac3a61fd5401ee1af5f8fe` |

The Inspector tag resolves to the pinned commit above. The fixture config sets `tasksExtension: true` and `transport: { type: "streamable-http", port: 3222, modern: true }`.

## Executed checks

| Check | Observed result | Disposition |
|---|---|---|
| Inspector composable test-server dependency install | `npm ci` completed | PASS |
| Build composable test server | `npm run test-servers:build` completed | PASS |
| Start fixture | Server logged `Composable server listening at http://127.0.0.1:3222/mcp` | PASS |
| `server/discover` over HTTP | HTTP 200; `supportedVersions` includes `2026-07-28` | PASS |
| Tasks extension discovery | `capabilities.extensions["io.modelcontextprotocol/tasks"]` present (empty object) | PASS |
| Server identity | `tasks-modern`, version `1.0.0` | PASS |
| `tools/list` over HTTP | HTTP 200; `modern_task`, `modern_input_task`, `modern_loop_task` advertised | PASS |

The smoke client used the modern per-request metadata envelope and `MCP-Protocol-Version: 2026-07-28`. It did not use the legacy `initialize` handshake.

## GitHub Actions evidence

- Successful run: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51492812931
- Run ID: `51492812931`
- Job ID: `159132522693`
- Tested EIS commit: `f045f474bfed60a769ac3a61fd5401ee1af5f8fe`
- Job conclusion: `success`
- Uploaded artifact ID: `17729662340`
- Uploaded artifact SHA-256: `9dc3f3d4c91cddec0e0393fb0cc747a4984ee77e8200b4f7407e792f03e11837`
- Artifact: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51492812931/artifacts/17729662340

The first workflow attempt failed before fixture startup because the Node setup cache path referred to the second checkout before that checkout existed. The workflow order was corrected; the successful run above performed all fixture and HTTP checks. This was a CI workflow setup defect, not a fixture/protocol failure.

## G1 conclusion

**G1 PASS.** The pinned Inspector modern-Tasks test server builds, starts, advertises the expected modern protocol version and Tasks extension, and responds to discovery and tool-list requests over Streamable HTTP.

## Explicit non-claims

This result does **not** establish:
- an Inspector web UI/manual session was exercised;
- modern task creation, polling, input-required/resumption, cancellation, or task result retrieval;
- an EIS MCP adapter or EIS Conductor integration;
- canonical EIS task ID / remote task ID / attempt binding;
- durable task state, crash recovery, idempotency, artifact custody, or evidence acceptance;
- full MCP Conformance framework coverage or formal certification;
- any provider/model capability or photonic computation.

Those are later gates. **G2 — isolated client round trip** is next; do not promote G1 into G2 or EIS acceptance.

---

**Institutional boundary:** Community infrastructure tests MCP behavior. EIS tests whether the resulting work is trustworthy.
