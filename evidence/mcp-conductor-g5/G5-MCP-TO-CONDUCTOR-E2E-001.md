# G5 MCP-to-Conductor End-to-End — CI Evidence

**Artifact:** EIS-MCP-TO-CONDUCTOR-E2E-001  
**Disposition:** PASS — synthetic MCP Tasks transport-to-Conductor integration  
**Final PR workflow run:** [51603486942](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51603486942)  
**Tested commit:** `8dc675ee5a3045130f1c5c2aef640505dc52cfc1`  
**Job ID:** `159497764749`  
**G4 suite:** 44 passed, 0 failures, 0 errors  
**G5 result:** PASS  
**Uploaded artifact ID:** `17775121864`  
**Uploaded ZIP SHA-256:** `c3dcbfb07bcc7c786fb600ea935002c2f83ed3a380cacaca68d94677f2c00971`

The artifact was downloaded, unpacked and inspected; its ZIP SHA-256 was independently recomputed.

## Observed end-to-end result

- Pinned MCP Inspector: 2.20.0, commit `635d44578c626287ecc31344199f28aaa1372c36`.
- Runtime: Node v24.22.1 / npm 11.19.1; CPython 3.13.18; `jsonschema==4.25.1`.
- MCP protocol: `2026-07-28`; server advertised `io.modelcontextprotocol/tasks`.
- Canonical EIS task: `EIS-MCP-TO-CONDUCTOR-E2E-001`.
- Remote MCP task: `a8efa2af-f618-42a0-9888-762fffb2cc1b`, distinct from the canonical EIS task ID.
- Remote status progression: `working`, `working`, `completed`; all polls used the same remote task ID and matching `Mcp-Name`.
- The completed result retained the EIS correlation marker.
- Artifact bytes: 305; independently recomputed SHA-256 `6bb7871fafb56dd4b18687e75606f5c648097da9d621c5c9ebca140e09463531`.
- G4 adapter disposition: `VALIDATED_FOR_EXAMINATION`; artifact custody check PASS.
- Re-submitting the exact receipt after the Conductor ledger append: idempotent; one `SPECIALIST_SUBMISSION_RECEIVED` receipt only.
- SQLite close/reopen and deterministic replay: PASS.
- Ledger integrity: valid; 11 events; head SHA-256 `8ab0b51f6d60fca6873a16deb3120b293aa49d8da9f9fbbcb5b8cd20027c8651`.
- EIS acceptance: `NOT_ISSUED`.

The Inspector fixture exposes task state through polling, not a remote event log. G5 therefore retains the raw poll trace in the MCP receipt and does **not** invent service event IDs or sequences in the G3 sidecar.

## Source hashes in the inspected artifact

- G5 MCP client: `214988657c67538884f2e4e8b08dc0cca6e94ccf4653265a2619f53b95988fc3`.
- G5 Python runner: `e085cd1b60a88625a539640192881378ac20a3483793b6b5a6e98554839604f0`.

## Diagnostic history

An initial run, [51602759624](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51602759624), failed at the fixture readiness probe because the first workflow version used an HTTP GET check against an MCP endpoint that does not provide a conventional root-page response. This was a harness readiness-check defect, not an MCP protocol or G4 failure. The probe was changed to a TCP port-open check. The corrected run [51602792408](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51602792408) passed.

A subsequent review caught that the fixture has no remote event-log API. The sidecar was corrected to leave its remote event list empty rather than fabricate service event IDs from local polling observations. The client now explicitly asserts that the remote task ID differs from the canonical EIS task ID. Finally, the retry result field was renamed to `conductor_submission_retry` to make clear that the test covers a repeated receipt after the Conductor append, not a lost network response after MCP task creation. The final PR workflow run [51603486942](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51603486942) passed all steps on the corrected code; its artifact was downloaded and inspected.

## Remaining adversarial work / scope boundary

Not tested end-to-end in G5: duplicate remote `tools/call` delivery, a lost response immediately after remote task creation, a crash between remote task creation and Conductor binding, remote task restart recovery, or corrupted-artifact injection through the live MCP path (G4 separately tests artifact mismatch rejection). The client-to-adapter handoff is a local receipt file in one CI job.

This PASS does not establish external-provider behavior, remote artifact URI retrieval/streaming, distributed leases/fencing, cancellation, push notifications, production multi-process durability, signed evidence, external ledger anchoring, EIS acceptance, HOTL approval or production readiness.
