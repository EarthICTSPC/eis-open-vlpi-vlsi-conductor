# G5 MCP-to-Conductor End-to-End — CI Evidence

**Artifact:** EIS-MCP-TO-CONDUCTOR-E2E-001  
**Disposition:** PASS — synthetic MCP Tasks transport-to-Conductor integration  
**Successful workflow run:** [51602792408](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51602792408)  
**Tested code/workflow commit:** `ef37b3db7da040f28e58b98729690abd9c63a5f3`  
**Job ID:** `159495439047`  
**G4 suite:** 44 passed, 0 failures, 0 errors  
**G5 result:** PASS  
**Uploaded artifact ID:** `17773808595`  
**Uploaded ZIP SHA-256:** `646cd93f1db1a991ef570bf9066ef67d701856fd809f2b28461085b908b1ea65`

## Observed end-to-end result

- Pinned MCP Inspector: 2.20.0, commit `635d44578c626287ecc31344199f28aaa1372c36`.
- Runtime: Node v24.22.1 / npm 11.19.1; CPython 3.13.18; `jsonschema==4.25.1`.
- MCP protocol: `2026-07-28`; server advertised `io.modelcontextprotocol/tasks`.
- Canonical EIS task: `EIS-MCP-TO-CONDUCTOR-E2E-001`.
- Remote MCP task: `12261df4-1ab3-4844-9e07-92d29e42a85a`.
- Remote status progression: `working`, `working`, `completed`; all polls used the same remote task ID and matching `Mcp-Name`.
- The completed result retained the EIS correlation marker.
- Artifact bytes: 305; independently recomputed SHA-256 `98addf7e88aa7f7b707a623da8e4f29ba628cb42ec47c0fcc9cc3617d392f6fe`.
- G4 adapter disposition: `VALIDATED_FOR_EXAMINATION`; artifact custody check PASS.
- Exact receipt retry after ledger commit: idempotent; one `SPECIALIST_SUBMISSION_RECEIVED` receipt only.
- SQLite close/reopen and deterministic replay: PASS.
- Ledger integrity: valid; 11 events; head SHA-256 `82feb56b657de781ece1e1860160e161bf9817be9217ed2b216c62a62fa885c3`.
- EIS acceptance: `NOT_ISSUED`.

## Diagnostic history

An initial run, [51602759624](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51602759624), failed at the fixture readiness probe because the first workflow version used an HTTP GET check against an MCP endpoint that does not provide a conventional root-page response. This was a harness readiness-check defect, not an MCP protocol or G4 failure. The probe was changed to a TCP port-open check. The subsequent run [51602792408](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51602792408) completed every step successfully and its uploaded artifact was downloaded, unpacked and inspected. The artifact ZIP SHA-256 above was independently recomputed.

## Scope boundary / nonclaims

This PASS applies only to the synthetic pinned Inspector fixture and local G4 adapter. The client-to-adapter transfer uses a local receipt file in one CI job. It does not establish external-provider behavior, remote artifact URI retrieval/streaming, distributed leases/fencing, cancellation, push notifications, service-side durable restart recovery, production multi-process durability, signed evidence, external ledger anchoring, EIS acceptance, HOTL approval or production readiness.
