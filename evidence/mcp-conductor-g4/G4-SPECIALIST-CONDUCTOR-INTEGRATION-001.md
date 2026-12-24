# G4 Specialist Conductor Integration — CI Evidence

**Gate:** G4  
**Disposition:** PASS — public synthetic local Conductor integration only  
**Workflow run:** [51601913734](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51601913734)  
**Tested commit:** `5e1b3c6e961df8a171e488ff06fafe6040b86d27`  
**Job ID:** `159491986222`  
**Tests:** 44 passed, 0 failures, 0 errors  
**Runtime:** CPython 3.13.18; jsonschema 4.25.1  
**Report artifact ID:** `17774478575`  
**Artifact SHA-256:** `d2a5f672443ed0526efc0f659844aa51b5b2a97ba5c976658d7692bc3857de8d`

## What passed

- Existing Wood runtime, orchestration, ledger and recovery tests.
- G3 specialist sidecar and artifact-manifest schema validation against the persisted task snapshot.
- EIS task, service task, current attempt, worker/version, status mapping, input and manifest-reference cross-binding.
- Scoped idempotency and binding-ID conflict rejection.
- Independent SHA-256 and byte-size recomputation for supplied artifact bytes.
- Missing artifact bytes return INCONCLUSIVE; mismatches return REJECTED.
- Remote service event sequence/IDs remain distinct from Conductor ledger event IDs.
- SQLite connection lifecycle closes cleanly; restart/replay retains hash-chain validity.
- Specialist result validation cannot issue or alter the Conductor machine verdict.

## Diagnostic history

- Earlier G4-only run #1 passed the 12 initial integration tests but exposed ResourceWarnings from the existing SQLite connection context. The ledger connection manager was corrected to close connections.
- Complete-suite run #5 failed on a pre-existing fixed-position assertion in `test_orchestrator.py`; the worker result event follows lifecycle events and is not guaranteed to occupy index 1. The assertion was corrected to test event membership.
- Final run #11 passed all 44 tests. Failed runs remain visible and are not counted as passing evidence.

## Boundary

The adapter is a local synthetic integration. It does not yet connect the raw MCP Tasks client to the ledger, retrieve artifacts from remote provider URIs, implement distributed leases/fencing, or provide production durability, signed evidence, EIS acceptance or HOTL approval.
