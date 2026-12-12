#!/usr/bin/env python3
"""EIS Kimina Lean Server compatibility smoke test.

Tests server health, a valid theorem, a rejected theorem, and real overlap
between two concurrent HTTP requests. Does not call a proof-generation model.
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from pathlib import Path
from typing import Any

import httpx

BASE_URL = os.environ.get("KIMINA_BASE_URL", "http://127.0.0.1:8000")
OUT = Path(os.environ.get("KIMINA_REPORT", "build/smoke-report.json"))


def has_error(result: dict[str, Any]) -> bool:
    response = result.get("response") or {}
    return any(m.get("severity") == "error" for m in response.get("messages", []))


def has_sorry(result: dict[str, Any]) -> bool:
    response = result.get("response") or {}
    return bool(response.get("sorries"))


async def check_one(client: httpx.AsyncClient, snippet_id: str, code: str) -> dict[str, Any]:
    response = await client.post(
        f"{BASE_URL}/api/check",
        json={
            "snippets": [{"id": snippet_id, "code": code}],
            "timeout": 60,
            "debug": True,
            "reuse": False,
        },
    )
    if response.is_error:
        raise RuntimeError(f'{snippet_id}: HTTP {response.status_code}: {response.text}')
    payload = response.json()
    assert len(payload.get("results", [])) == 1, payload
    return payload["results"][0]


async def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {
        "experiment": "EIS-KIMINA-LEAN-INTEGRATION-001",
        "milestone": "LEAN_4_36_0_SERVER_COMPATIBILITY_SMOKE",
        "scope": "Kimina server verification only; no prover model or training",
        "lean_version_expected": "4.36.0",
        "server_commit": os.environ.get("KIMINA_SERVER_COMMIT", "UNSET"),
        "repl_commit": os.environ.get("KIMINA_REPL_COMMIT", "UNSET"),
        "mathlib_commit": os.environ.get("KIMINA_MATHLIB_COMMIT", "UNSET"),
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        health = await client.get(f"{BASE_URL}/health")
        health.raise_for_status()
        report["health"] = health.json()
        assert report["health"].get("status") == "ok", report["health"]

        good = await check_one(
            client,
            "eis-smoke-good",
            "theorem eis_smoke_good : (1 : Nat) = 1 := by rfl",
        )
        assert not good.get("error"), good
        assert not has_error(good), good
        assert not has_sorry(good), good
        report["known_good"] = {
            "id": good.get("id"),
            "lean_time_seconds": good.get("time"),
            "diagnostics": good.get("diagnostics"),
            "result": "PASS",
        }

        bad = await check_one(
            client,
            "eis-smoke-invalid",
            "theorem eis_smoke_invalid : (1 : Nat) = 2 := by rfl",
        )
        assert not bad.get("error"), bad
        assert has_error(bad), bad
        report["known_invalid"] = {
            "id": bad.get("id"),
            "lean_time_seconds": bad.get("time"),
            "error_messages": [
                m.get("data")
                for m in (bad.get("response") or {}).get("messages", [])
                if m.get("severity") == "error"
            ],
            "result": "REJECTED_AS_EXPECTED",
        }

        # Each request must receive a distinct REPL. IO.sleep keeps both
        # processes occupied long enough to distinguish overlap from import
        # caching or merely concurrent HTTP submission.
        async def delayed_check(index: int) -> dict[str, Any]:
            return await check_one(
                client,
                f"eis-concurrency-{index}",
                "#eval IO.sleep 1800",
            )

        started = time.perf_counter()
        concurrent = await asyncio.gather(delayed_check(1), delayed_check(2))
        wall_seconds = time.perf_counter() - started
        assert all(not item.get("error") and not has_error(item) for item in concurrent), concurrent

        repl_times = [float(item.get("time", 0.0)) for item in concurrent]
        repl_ids = [
            (item.get("diagnostics") or {}).get("repl_uuid")
            for item in concurrent
        ]
        assert all(repl_ids), concurrent
        assert len(set(repl_ids)) == 2, concurrent
        sum_repl_seconds = sum(repl_times)
        overlap_ratio = wall_seconds / sum_repl_seconds if sum_repl_seconds else 999.0
        assert min(repl_times) >= 1.2, repl_times
        assert overlap_ratio < 0.80, {
            "wall_seconds": wall_seconds,
            "repl_times": repl_times,
            "overlap_ratio": overlap_ratio,
        }
        report["concurrency"] = {
            "request_count": 2,
            "distinct_repl_ids": repl_ids,
            "per_request_lean_seconds": repl_times,
            "sum_lean_seconds": sum_repl_seconds,
            "wall_seconds": wall_seconds,
            "wall_to_sum_ratio": overlap_ratio,
            "result": "PASS_ACTUAL_OVERLAP",
        }

    report["status"] = "PASS"
    OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    asyncio.run(main())
