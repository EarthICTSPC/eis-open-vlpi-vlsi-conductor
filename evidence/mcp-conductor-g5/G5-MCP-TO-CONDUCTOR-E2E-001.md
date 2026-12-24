# G5 MCP-to-Conductor End-to-End — CI Evidence

**Artifact:** EIS-MCP-TO-CONDUCTOR-E2E-001  
**Disposition:** PASS — synthetic MCP Tasks transport-to-Conductor integration  
**Final pull-request workflow run:** [51603158635](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51603158635)  
**Tested commit:** `0e4a87dfcc3670448c7bfd996881938b2730f656`  
**Job ID:** `159496675765`  
**G4 suite:** 44 passed, 0 failures, 0 errors  
**G5 result:** PASS  
**Uploaded artifact ID:** `17774929528`  
**Uploaded ZIP SHA-256:** `b9f009e3be5efcbb047f1fd4847cb35b48d84a8657e240c003de25b345dbd33c`

The artifact was downloaded, unpacked and inspected; its ZIP SHA-256 was independently recomputed.

## Observed end-to-end result

- Pinned MCP Inspector: 2.20.0, commit `635d44578c626287ecc31344199f28aaa1372c36`.
- Runtime: Node v24.22.1 / npm 11.19.1; CPython 3.13.18; `jsonschema==4.25.1`.
- MCP protocol: `2026-07-28`; server advertised `io.modelcontextprotocol/tasks`.
- Canonical EIS task: `EIS-MCP-TO-CONDUCTOR-E2E-001`.
- Remote MCP task: `65fdf9c8-7835-44e8-b5cf-076db5c0f806`, distinct from the canonical EIS task ID.
- Remote status progression: `working`, `working`, `completed`; all polls used the same remote task ID and matching `Mcp-Name`.
- The completed result retained the EIS correlation marker.
- Artifact bytes: 305; independently recomputed SHA-256 `d897e289699928cc3cecc8bffe473df8591302ee4d167f41d517c759805d09ee`.
- G4 adapter disposition: `VALIDATED_FOR_EXAMINATION`; artifact custody check PASS.
- Exact receipt retry after ledger commit: idempotent; one `SPECIALIST_SUBMISSION_RECEIVED` receipt only.
- SQLite close/reopen and deterministic replay: PASS.
- Ledger integrity: valid; 11 events; head SHA-256 `c96a798951d7895ff45e738e93f3b8ce9f6c49eba4d35c268266d2427339985b`.
- EIS acceptance: `NOT_ISSUED`.

The Inspector fixture exposes task state through polling, not a remote event log. Therefore G5 retains the raw poll trace in the MCP receipt and does **not** invent service event IDs or sequences in the G3 sidecar.

## Diagnostic history

An initial run, [51602759624](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51602759624), failed at the fixture readiness probe because the first workflow version used an HTTP GET check against an MCP endpoint that does not provide a conventional root-page response. This was a harness readiness-check defect, not an MCP protocol or G4 failure. The probe was changed to a TCP port-open check. The corrected run [51602792408](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51602792408) passed.

A subsequent review caught that the fixture had no remote event-log API: the first sidecar draft mapped locally observed poll statuses into synthetic service event IDs. That was corrected by leaving the sidecar's remote event list empty and preserving poll observations only in the raw MCP receipt. The Node client also gained an explicit assertion that the remote task ID differs from the canonical EIS task ID. The final PR workflow run [51603158635](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51603158635) passed all steps on the corrected code. Its evidence artifact was downloaded and inspected.

## Scope boundary / nonclaims

This PASS applies only to the synthetic pinned Inspector fixture and local G4 adapter. The client-to-adapter transfer uses a local receipt file in one CI job. It does not establish external-provider behavior, remote artifact URI retrieval/streaming, distributed leases/fencing, cancellation, push notifications, service-side durable restart recovery, production multi-process durability, signed evidence, external ledger anchoring, EIS acceptance, HOTL approval or production readiness.
