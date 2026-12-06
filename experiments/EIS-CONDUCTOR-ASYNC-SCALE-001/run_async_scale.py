#!/usr/bin/env python3
"""Synthetic bounded-concurrency benchmark for EIS CONDUCTOR async scheduling."""

from __future__ import annotations

import asyncio
import csv
import importlib.metadata as metadata
import json
import resource
import statistics
import time
from pathlib import Path

from mcp import Client
from mcp.server import MCPServer

MAX_ACTIVE = 8
MAX_OUTSTANDING = 64
server = MCPServer("EIS CONDUCTOR async scale probe")
slots = asyncio.Semaphore(MAX_ACTIVE)
outstanding = 0
active = 0
max_active = 0
accepted = 0
rejected = 0
completed = 0
queue_wait_ms: list[float] = []
service_ms: list[float] = []
latency_ms: list[float] = []
committed: dict[str, dict] = {}
fail_once_seen: set[str] = set()
side_effect_commits: dict[str, int] = {}
cancelled_ids: set[str] = set()
retry_attempts = 0


@server.tool()
async def run_job(
    job_id: str,
    idempotency_key: str,
    duration_ms: int = 30,
    attempt: int = 1,
    fail_once: bool = False,
) -> dict:
    """Execute one synthetic job under bounded admission and active slots."""
    global outstanding, active, max_active, accepted, rejected, completed, retry_attempts

    if outstanding >= MAX_OUTSTANDING:
        rejected += 1
        return {"status": "REJECTED", "reason": "admission_capacity"}

    outstanding += 1
    accepted += 1
    queued_at = time.perf_counter()
    try:
        async with slots:
            started = time.perf_counter()
            queue_wait_ms.append((started - queued_at) * 1000)
            active += 1
            max_active = max(max_active, active)
            try:
                if idempotency_key in committed:
                    return {"status": "DEDUPLICATED", "result": committed[idempotency_key]}

                if fail_once and idempotency_key not in fail_once_seen and attempt == 1:
                    fail_once_seen.add(idempotency_key)
                    retry_attempts += 1
                    raise RuntimeError("INJECTED_TRANSIENT_FAILURE")

                await asyncio.sleep(max(1, duration_ms) / 1000)
                result = {"job_id": job_id, "completed": True}
                # This is the synthetic commit boundary. The idempotency ledger
                # prevents duplicate logical effects on repeated delivery.
                if idempotency_key not in committed:
                    committed[idempotency_key] = result
                    side_effect_commits[idempotency_key] = side_effect_commits.get(idempotency_key, 0) + 1
                completed += 1
                return {"status": "SUCCEEDED", "result": result}
            finally:
                service_ms.append((time.perf_counter() - started) * 1000)
                active -= 1
    except asyncio.CancelledError:
        cancelled_ids.add(job_id)
        raise
    except RuntimeError as exc:
        return {"status": "RETRYABLE_FAILURE", "reason": str(exc)}
    finally:
        outstanding -= 1


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, int((len(ordered) - 1) * p))], 3)


async def run_load_sweep(client, concurrency: int) -> dict:
    global queue_wait_ms, service_ms, latency_ms, max_active, accepted, rejected, completed
    queue_wait_ms, service_ms, latency_ms = [], [], []
    max_active = accepted = rejected = completed = 0
    calls = min(concurrency, 80)
    start = time.perf_counter()

    async def invoke(i: int):
        t0 = time.perf_counter()
        result = await client.call_tool(
            "run_job",
            {
                "job_id": f"load-{concurrency}-{i}",
                "idempotency_key": f"load-{concurrency}-{i}",
                "duration_ms": 12 + (i % 4) * 12,
                "attempt": 1,
                "fail_once": False,
            },
        )
        latency_ms.append((time.perf_counter() - t0) * 1000)
        return result

    results = await asyncio.gather(*(invoke(i) for i in range(calls)))
    elapsed = time.perf_counter() - start
    successes = sum(1 for r in results if getattr(r, "isError", False) is False)
    return {
        "offered_concurrency": concurrency,
        "calls_submitted": calls,
        "accepted": accepted,
        "rejected": rejected,
        "completed": completed,
        "client_results": successes,
        "elapsed_seconds": round(elapsed, 6),
        "throughput_jobs_per_second": round(completed / elapsed, 3) if elapsed else 0,
        "latency_p50_ms": percentile(latency_ms, 0.50),
        "latency_p95_ms": percentile(latency_ms, 0.95),
        "latency_p99_ms": percentile(latency_ms, 0.99),
        "queue_wait_p50_ms": percentile(queue_wait_ms, 0.50),
        "queue_wait_p95_ms": percentile(queue_wait_ms, 0.95),
        "service_time_p50_ms": percentile(service_ms, 0.50),
        "service_time_p95_ms": percentile(service_ms, 0.95),
        "max_active_handlers": max_active,
        "active_limit": MAX_ACTIVE,
        "admission_limit": MAX_OUTSTANDING,
    }


async def main() -> None:
    global max_active, accepted, rejected, completed, retry_attempts
    Path("artifacts").mkdir(exist_ok=True)
    sweep = []
    async with Client(server) as client:
        for concurrency in (2, 4, 8, 16, 32, 64):
            row = await run_load_sweep(client, concurrency)
            if row["max_active_handlers"] > MAX_ACTIVE:
                raise AssertionError("active handler limit exceeded")
            sweep.append(row)

        # Explicit overload probe: 80 simultaneous submissions against a
        # 64-request admission bound. Excess requests must be rejected, not queued
        # without limit or silently dropped.
        accepted = rejected = completed = max_active = 0
        queue_wait_ms.clear()
        service_ms.clear()
        overload_calls = [
            client.call_tool("run_job", {
                "job_id": f"overload-{i}",
                "idempotency_key": f"overload-{i}",
                "duration_ms": 120,
                "attempt": 1,
                "fail_once": False,
            })
            for i in range(80)
        ]
        await asyncio.gather(*overload_calls)
        overload = {
            "offered": 80,
            "accepted": accepted,
            "rejected": rejected,
            "completed": completed,
            "max_active_handlers": max_active,
            "admission_limit": MAX_OUTSTANDING,
            "status": "PASS" if rejected > 0 and accepted <= MAX_OUTSTANDING else "FAIL",
        }
        if overload["status"] != "PASS":
            raise AssertionError(f"bounded admission/backpressure failed: {overload}")

        # Explicit duplicate delivery: two invocations, one logical commit.
        dup_key = "idempotency-proof-001"
        first = await client.call_tool("run_job", {
            "job_id": "idempotency-first", "idempotency_key": dup_key,
            "duration_ms": 5, "attempt": 1, "fail_once": False
        })
        second = await client.call_tool("run_job", {
            "job_id": "idempotency-replay", "idempotency_key": dup_key,
            "duration_ms": 5, "attempt": 1, "fail_once": False
        })
        if side_effect_commits.get(dup_key, 0) != 1:
            raise AssertionError("idempotency invariant violated")

        # One injected transient failure followed by one bounded retry.
        retry_key = "retry-proof-001"
        first_retry = await client.call_tool("run_job", {
            "job_id": "retry-attempt-1", "idempotency_key": retry_key,
            "duration_ms": 5, "attempt": 1, "fail_once": True
        })
        second_retry = await client.call_tool("run_job", {
            "job_id": "retry-attempt-2", "idempotency_key": retry_key,
            "duration_ms": 5, "attempt": 2, "fail_once": True
        })
        if side_effect_commits.get(retry_key, 0) != 1:
            raise AssertionError("retry duplicated committed effect")

        # Cancellation is checked at the MCP client-call task boundary.
        cancel_task = asyncio.create_task(client.call_tool("run_job", {
            "job_id": "cancel-proof-001", "idempotency_key": "cancel-proof-001",
            "duration_ms": 500, "attempt": 1, "fail_once": False
        }))
        await asyncio.sleep(0.03)
        cancel_task.cancel()
        try:
            await cancel_task
        except asyncio.CancelledError:
            pass
        await asyncio.sleep(0.02)

    if any(row["max_active_handlers"] > MAX_ACTIVE for row in sweep):
        raise AssertionError("bounded concurrency failed")

    output = {
        "experiment": "EIS-CONDUCTOR-ASYNC-SCALE-001",
        "official_mcp_sdk": metadata.version("mcp"),
        "transport": "in_memory",
        "synthetic_only": True,
        "max_active_limit": MAX_ACTIVE,
        "max_outstanding_limit": MAX_OUTSTANDING,
        "sweep": sweep,
        "backpressure": overload,
        "idempotency": {
            "duplicate_submissions": 2,
            "committed_effects": side_effect_commits.get(dup_key, 0),
            "status": "PASS" if side_effect_commits.get(dup_key, 0) == 1 else "FAIL",
        },
        "retry": {
            "attempts": 2,
            "injected_transient_failures": retry_attempts,
            "committed_effects": side_effect_commits.get(retry_key, 0),
            "status": "PASS" if side_effect_commits.get(retry_key, 0) == 1 else "FAIL",
        },
        "cancellation": {
            "cancelled_job_observed": "cancel-proof-001" in cancelled_ids,
            "status": "PASS" if "cancel-proof-001" in cancelled_ids else "NOT_CONFIRMED",
        },
        "process_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024,
        "remote_service_contacted": False,
        "paid_simulation_submitted": False,
    }
    if output["idempotency"]["status"] != "PASS" or output["retry"]["status"] != "PASS":
        raise AssertionError("idempotency/retry acceptance failed")
    if output["cancellation"]["status"] != "PASS":
        raise AssertionError("client cancellation did not propagate to handler")

    Path("artifacts/async_scale_results.json").write_text(
        json.dumps(output, indent=2) + "\n", encoding="utf-8"
    )
    with Path("artifacts/async_scale_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(sweep[0].keys()))
        writer.writeheader()
        writer.writerows(sweep)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
