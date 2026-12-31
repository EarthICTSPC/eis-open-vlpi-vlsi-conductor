# EIS MCP Inspector G2 — Isolated Modern Tasks Client Round Trip

**Artifact:** EIS-MCP-INTEROPERABILITY-TEST-001  
**Gate:** G2 — isolated client round trip  
**Disposition:** **PASS**  
**Tested EIS commit:** `0240b04850ee02a0015cb18261ca3f5b43aebac3`  
**Runtime:** Node v24.22.1; npm 11.19.1; GitHub Actions Ubuntu runner  
**Protocol:** MCP 2026-07-28; `io.modelcontextprotocol/tasks`  
**Transport:** Streamable HTTP  
**Fixture:** MCP Inspector 2.20.0, commit `635d44578c626287ecc31344199f28aaa1372c36`

## Pinned inputs and hashes

| Item | Value |
|---|---|
| Inspector fixture | `test-servers/configs/tasks-modern-http.json` |
| Fixture SHA-256 | `a25bb3757a094927cd8edae81ac6b87ddedbce525d3d84a860e2ef7ef52ac3f2` |
| EIS client | `tests/mcp-inspector-g2/roundtrip.mjs` |
| EIS client SHA-256 | `936bf925f2cd852215a05edf81d06ea73d2c3094b7c39ffca961e1c3971bc9b2` |
| Inspector commit | `635d44578c626287ecc31344199f28aaa1372c36` |
| Node / npm | `v24.22.1 / 11.19.1` |

## Executed protocol exchange

1. `server/discover` returned HTTP 200 and advertised protocol `2026-07-28` and extension `io.modelcontextprotocol/tasks`.
2. Client sent `tools/call` for `modern_task`, declaring the Tasks extension in `io.modelcontextprotocol/clientCapabilities`.
3. The request included `Mcp-Method: tools/call` and `Mcp-Name: modern_task`.
4. Server returned HTTP 200 with `resultType: "task"`, status `working`, and remote task ID `cd43dc43-9e59-4549-9e0e-ad70ec45954e`.
5. Client issued three `tasks/get` requests using that same task ID. Each included `Mcp-Method: tasks/get` and `Mcp-Name` equal to the exact remote task ID.
6. Observed status progression: `working` → `working` → `completed`.
7. Final `tasks/get` response included the completed tool result inline. The result echoed `EIS synthetic correlation EIS-MCP-G2-ROUNDTRIP-001`.

## Assertions

| Assertion | Result |
|---|---|
| Server advertises Tasks extension | PASS |
| Task creation returns a remote handle | PASS |
| Remote handle distinct from synthetic EIS task ID | PASS |
| Polling uses the same remote handle | PASS |
| Tasks requests carry required `Mcp-Name` | PASS |
| Canonical correlation marker survives round trip | PASS |
| Result retrieved inline from `tasks/get` | PASS |
| No EIS acceptance decision emitted | PASS |
| No legacy `tasks/result` method used | PASS |

## GitHub Actions evidence

Primary successful run (push event):

- Run: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51493888006
- Run ID: `51493888006`
- Job ID: `159136068638`
- Conclusion: `success`
- Artifact ID: `17728864713`
- Artifact SHA-256: `24c3f7e9a4522dc0318eb51762ff90c85ef7a21ae2523ba937bf9e5a9dda8d5c`
- Artifact: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51493888006/artifacts/17728864713

The same tested commit also passed the pull-request-triggered workflow:

- Run: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51493881651
- Job ID: `159136046462`
- Conclusion: `success`

## Debugging history preserved

Earlier G2 attempts failed before passing:
- The first client attempt raced fixture startup and failed with `fetch failed`; readiness retry was added.
- The next attempt omitted the required per-request `io.modelcontextprotocol/protocolVersion` envelope member; the server returned HTTP 400 and the client was corrected.
- The next attempt omitted `Mcp-Name` for `tools/call`; the server returned HTTP 400 identifying the missing header. The client was corrected to send the tool name on `tools/call` and task ID on `tasks/get`.

These failures were preserved in GitHub Actions history and informed the final passing implementation. They are not counted as passes.

## G2 conclusion

**G2 PASS — isolated wire-level client round trip.** The client discovered the modern Tasks extension, invoked a task-augmented tool call, received and retained the remote task handle, polled the same handle three times, and retrieved the completed result over Streamable HTTP with the required routing headers.

## Scope limits — do not promote this result

This was a small raw-HTTP/JSON-RPC client harness, not a production EIS adapter or SDK implementation. The canonical EIS task ID to service task ID correlation existed only in the isolated process and in the synthetic message marker. It was not persisted to the Conductor ledger or a validated EIS sidecar.

This test does **not** establish:
- durable identity mapping or attempt binding;
- idempotency or duplicate-submit behavior;
- service or Conductor restart recovery;
- input-required/resumption or cancellation;
- artifact production, custody, digest verification or provenance;
- producer resistance to acceptance forgery;
- full MCP core conformance or formal certification;
- provider/model capability or physical photonic computation.

**Next gate: G3 — EIS contract validation and negative fixtures.** Resolve the schema questions before G4 Conductor integration.

---

**Institutional boundary:** Community infrastructure tests MCP. EIS tests whether the resulting work is trustworthy.
