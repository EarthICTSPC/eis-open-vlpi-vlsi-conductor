# EIS-ASYNC-DEMO-001 — Test Record 001

**Status:** LOCAL TEST PASS + GITHUB ACTIONS CI PASS  
**Date:** 2026-12-23  
**Local environment:** Python 3.13.5, Linux; Python standard library only  
**CI environment:** GitHub Actions, CPython 3.13.18, ubuntu-latest  
**Local command:** `python3 -W error::ResourceWarning -m unittest -v`  
**CI command:** `python -W error::ResourceWarning -m unittest -v`

## Result

**5 tests passed; 0 failed; 0 errors** in both the local run and the final CI run.

| Test | Result |
|---|---|
| Submit, poll, retrieve result | PASS |
| Duplicate idempotency key returns same service task | PASS |
| Reuse idempotency key with different payload is rejected | PASS |
| Event history can be retrieved | PASS |
| Interrupted working task is requeued after service restart | PASS |

## GitHub Actions evidence

- Final passing run #6: https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51477613175
- Run ID: `51477613175`
- Job ID: `159082060125`
- Tested head commit: `73183cc238183adab99dbd6f639302e4a9275ac4`
- Conclusion: SUCCESS; log confirms all five tests passed.

The earlier run #5 (`51477606942`) failed because it executed an intermediate branch commit where the service API had been changed to require `eis_task_id` but the test file still used the preceding request shape. The next commit synchronized the test and service contract; run #6 passed. The initial failure is preserved as part of the engineering history, not hidden or counted as a pass.

## Source digests

SHA-256 values computed over the local files used for the passing five-test run:

| File | SHA-256 |
|---|---|
| `server.py` | `0192113f44004d6a67d89392a3f0fe096790d546e658452061c29f1adb2f3a09` |
| `test_server.py` | `be29e980f1954ddf5edda0f31d39a9accf0e0f825b2a4269a46204e61aee6406` |
| `README.md` | `94f8202c89bfd41c10e62649bc9390ade1b26e675bc2c74760dba52c0c3d4fa3` |

## Evidence boundary

The test exercises a local HTTP specialist service backed by SQLite, a background worker, service-local task IDs bound to caller-supplied EIS task IDs, polling, idempotency and a simulated restart recovery path. It does not demonstrate real power-loss durability, multi-process/multi-host leases, exactly-once execution, push notifications, subscription, MCP Tasks protocol support, authentication, production security, or physical photonic work.

The passing CI run is computational test evidence for this prototype only. It is not EIS Conductor acceptance or provider/service conformance.
