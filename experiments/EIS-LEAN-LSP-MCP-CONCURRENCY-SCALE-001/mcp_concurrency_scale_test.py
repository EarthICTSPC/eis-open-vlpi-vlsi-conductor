from __future__ import annotations

import asyncio
import json
import os
import statistics
import sys
import time
from contextlib import AsyncExitStack
from datetime import datetime, timezone
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT = Path(os.environ["EIS_MCP_PROJECT"]).resolve()
BOOTSTRAP = Path(__file__).with_name("mcp_server_bootstrap.py").resolve()
TRACE = Path(os.environ.get("EIS_MCP_TRACE_FILE", "mcp-scale-trace.jsonl")).resolve()
REPORT = Path(os.environ.get("EIS_MCP_REPORT", "mcp-scale-report.json")).resolve()
FILES = ["EISLeanclientSmoke/Good.lean", "EISLeanclientSmoke/GoodTwo.lean"]
LEVELS = [2, 4, 8, 16]
REPETITIONS = 3


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    index = min(len(ordered) - 1, max(0, int((len(ordered) - 1) * p)))
    return ordered[index]


def peak_concurrency(rows: list[dict]) -> int:
    events = []
    for row in rows:
        events.append((row["started_monotonic_ns"], 1))
        events.append((row["ended_monotonic_ns"], -1))
    active = peak = 0
    for _, delta in sorted(events, key=lambda item: (item[0], item[1])):
        active += delta
        peak = max(peak, active)
    return peak


async def main() -> None:
    started_utc = datetime.now(timezone.utc).isoformat()
    TRACE.parent.mkdir(parents=True, exist_ok=True)
    TRACE.unlink(missing_ok=True)
    env = os.environ.copy()
    env["EIS_MCP_TRACE_FILE"] = str(TRACE)
    env["LEAN_PROJECT_PATH"] = str(PROJECT)
    env["LEAN_LOG_LEVEL"] = "NONE"
    params = StdioServerParameters(command=sys.executable, args=[str(BOOTSTRAP)], env=env, cwd=str(PROJECT))
    results = []
    all_responses = []
    async with AsyncExitStack() as stack:
        read_stream, write_stream = await stack.enter_async_context(stdio_client(params))
        session = await stack.enter_async_context(ClientSession(read_stream, write_stream))
        await session.initialize()

        async def request(file_path: str, level: int, repetition: int) -> dict:
            started = time.monotonic_ns()
            try:
                result = await session.call_tool("lean_diagnostic_messages", {"file_path": file_path})
                ended = time.monotonic_ns()
                texts = [getattr(item, "text", "") for item in getattr(result, "content", []) if getattr(item, "type", None) == "text"]
                structured = getattr(result, "structuredContent", None)
                failed = bool(getattr(result, "isError", False))
                return {"level": level, "repetition": repetition, "file_path": file_path,
                        "started_monotonic_ns": started, "ended_monotonic_ns": ended,
                        "latency_ms": (ended-started)/1_000_000, "is_error": failed,
                        "structured_content": structured, "text": texts}
            except Exception as exc:
                ended = time.monotonic_ns()
                return {"level": level, "repetition": repetition, "file_path": file_path,
                        "started_monotonic_ns": started, "ended_monotonic_ns": ended,
                        "latency_ms": (ended-started)/1_000_000, "is_error": True,
                        "exception": type(exc).__name__ + ": " + str(exc)}

        for level in LEVELS:
            for repetition in range(1, REPETITIONS + 1):
                batch_started = time.monotonic_ns()
                batch = [request(FILES[i % len(FILES)], level, repetition) for i in range(level)]
                batch_results = await asyncio.gather(*batch)
                batch_ended = time.monotonic_ns()
                all_responses.extend(batch_results)
                results.append({"concurrency": level, "repetition": repetition,
                                "batch_started_monotonic_ns": batch_started,
                                "batch_ended_monotonic_ns": batch_ended,
                                "calls": len(batch_results),
                                "successes": sum(not x["is_error"] for x in batch_results),
                                "errors": sum(x["is_error"] for x in batch_results),
                                "client_latency_ms": {
                                    "min": min(x["latency_ms"] for x in batch_results),
                                    "median": statistics.median(x["latency_ms"] for x in batch_results),
                                    "p95": percentile([x["latency_ms"] for x in batch_results], .95),
                                    "max": max(x["latency_ms"] for x in batch_results)}})

    rows = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line.strip()]
    summaries = []
    for level in LEVELS:
        trials = []
        for trial in [x for x in results if x["concurrency"] == level]:
            selected = [x for x in rows
                        if x["started_monotonic_ns"] >= trial["batch_started_monotonic_ns"]
                        and x["ended_monotonic_ns"] <= trial["batch_ended_monotonic_ns"]]
            trials.append({"repetition": trial["repetition"],
                           "server_diagnostic_records": len(selected),
                           "peak_server_side_overlap": peak_concurrency(selected) if selected else 0,
                           "server_diagnostic_duration_ms": [x["duration_ns"]/1_000_000 for x in selected]})
        summaries.append({"concurrency": level, "trials": trials,
                          "total_server_diagnostic_records": sum(x["server_diagnostic_records"] for x in trials),
                          "max_observed_server_side_overlap": max((x["peak_server_side_overlap"] for x in trials), default=0)})
    failures = sum(x["is_error"] for x in all_responses)
    report = {"experiment": "EIS-LEAN-LSP-MCP-CONCURRENCY-SCALE-001",
              "started_utc": started_utc, "finished_utc": datetime.now(timezone.utc).isoformat(),
              "status": "PASS" if failures == 0 and len(rows) == len(all_responses) else "FAIL",
              "inputs": {"lean_toolchain": "v4.36.0", "python": "3.11",
                         "lean_lsp_mcp_version": "0.33.0",
                         "lean_lsp_mcp_source_commit": "7932203d79db213852db215835bd79c943bb99b0",
                         "leanclient_version": "0.13.2", "mcp_sdk_version": "2.2.0",
                         "transport": "stdio", "mcp_server_processes": 1,
                         "mcp_client_sessions": 1, "concurrency_levels": LEVELS,
                         "repetitions_per_level": REPETITIONS},
              "acceptance": {"total_calls": len(all_responses), "server_trace_records": len(rows),
                             "tool_errors": failures,
                             "mcp_worker_pids": sorted({x["mcp_worker_pid"] for x in rows}),
                             "lean_server_pids": sorted({x["lean_server_pid"] for x in rows if x["lean_server_pid"] is not None})},
              "trial_results": results, "server_overlap_by_level": summaries,
              "mcp_responses": all_responses, "server_traces": rows}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    if report["status"] != "PASS":
        raise AssertionError("Concurrency scale acceptance failed; inspect attached report and trace")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        report_path = Path(os.environ.get("EIS_MCP_REPORT", "mcp-scale-report.json"))
        if not report_path.exists():
            report_path.write_text(json.dumps({"experiment": "EIS-LEAN-LSP-MCP-CONCURRENCY-SCALE-001",
                                               "status": "FAIL", "failure": type(exc).__name__ + ": " + str(exc)}, indent=2) + "\n")
        raise
