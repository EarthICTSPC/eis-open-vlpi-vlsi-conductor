# EIS-ASYNC-DEMO-001 — Local Test Record 001

**Status:** LOCAL TEST PASS — CI pending  
**Date:** 2026-12-23  
**Environment:** Python 3.13.5, Linux; Python standard library only  
**Command:** `python3 -W error::ResourceWarning -m unittest -v`

## Result

**5 tests passed; 0 failed; 0 errors.** Runtime approximately 2.7 seconds.

| Test | Result |
|---|---|
| Submit, poll, retrieve result | PASS |
| Duplicate idempotency key returns same task | PASS |
| Reuse idempotency key with different payload is rejected | PASS |
| Event history can be retrieved | PASS |
| Interrupted working task is requeued after service restart | PASS |

## Source digests

SHA-256 values computed over the local files used for the passing run:

| File | SHA-256 |
|---|---|
| `server.py` | `2d3156c7a05c2e7c2ffcfb8e5da2929782d2fc98670b5e2fdd06616e8f929bcd` |
| `test_server.py` | `d9dfe91b5eea0e14386bb45512ccb5963190a090cf6a20335d7249301fa0947c` |
| `README.md` | `1a314811284d46bb0d0bfdf6ebb15c0a67d847289eada25fcdd2b6d2dfd65ed4` |

## Evidence boundary

The test exercises a local HTTP service backed by SQLite, a background worker, durable task IDs, polling, idempotency and a simulated restart recovery path. It does not demonstrate real power-loss durability, multi-process/multi-host leases, exactly-once execution, push notifications, subscription, MCP Tasks protocol support, authentication, production security, or physical photonic work.

The CI workflow has been added but has not yet run. This record is local execution evidence only; GitHub Actions must independently reproduce the test result.
