from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from contextlib import AsyncExitStack
from datetime import datetime, timezone
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT = Path(os.environ["EIS_MCP_PROJECT"]).resolve()
BOOTSTRAP = Path(__file__).with_name("mcp_server_bootstrap.py").resolve()
TRACE = Path(os.environ.get("EIS_MCP_TRACE_FILE", "mcp-trace.jsonl")).resolve()
REPORT = Path(os.environ.get("EIS_MCP_REPORT", "mcp-single-server-report.json")).resolve()
FILES = [
    "EISLeanclientSmoke/Good.lean",
    "EISLeanclientSmoke/GoodTwo.lean",
]


async def main() -> None:
    started_utc = datetime.now(timezone.utc).isoformat()
    TRACE.parent.mkdir(parents=True, exist_ok=True)
    TRACE.unlink(missing_ok=True)

    env = os.environ.copy()
    env["EIS_MCP_TRACE_FILE"] = str(TRACE)
    env["LEAN_PROJECT_PATH"] = str(PROJECT)
    env["LEAN_LOG_LEVEL"] = "NONE"
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(BOOTSTRAP)],
        env=env,
        cwd=str(PROJECT),
    )

    async with AsyncExitStack() as stack:
        read_stream, write_stream = await stack.enter_async_context(stdio_client(params))
        session = await stack.enter_async_context(ClientSession(read_stream, write_stream))
        await session.initialize()

        async def request(file_path: str) -> dict:
            call_started = time.monotonic_ns()
            result = await session.call_tool(
                "lean_diagnostic_messages", {"file_path": file_path}
            )
            call_ended = time.monotonic_ns()
            return {
                "file_path": file_path,
                "mcp_call_started_monotonic_ns": call_started,
                "mcp_call_ended_monotonic_ns": call_ended,
                "is_error": bool(getattr(result, "isError", False)),
                "structured_content": getattr(result, "structuredContent", None),
                "text": [
                    getattr(item, "text", "")
                    for item in getattr(result, "content", [])
                    if getattr(item, "type", None) == "text"
                ],
            }

        # Both requests share this one initialized MCP ClientSession and
        # therefore the same stdio server process.
        responses = await asyncio.gather(
            request(FILES[0]),
            request(FILES[1]),
        )

    rows = [
        json.loads(line)
        for line in TRACE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    traces = [row for row in rows if row["file_path"] in FILES]
    if len(traces) != 2:
        raise AssertionError(f"Expected two server-side diagnostics records, got {traces}")

    worker_pids = {row["mcp_worker_pid"] for row in traces}
    lean_pids = {row["lean_server_pid"] for row in traces}
    overlap_start = max(row["started_monotonic_ns"] for row in traces)
    overlap_end = min(row["ended_monotonic_ns"] for row in traces)
    overlap_ns = max(0, overlap_end - overlap_start)

    if any(item["is_error"] for item in responses):
        raise AssertionError(f"An MCP tool call returned isError: {responses}")
    if len(worker_pids) != 1:
        raise AssertionError(f"Expected one MCP worker PID, got {sorted(worker_pids)}")
    if len(lean_pids) != 1 or None in lean_pids:
        raise AssertionError(f"Expected one shared Lean server PID, got {sorted(lean_pids)}")
    if overlap_ns <= 0:
        raise AssertionError(f"Single-server diagnostics did not overlap: {traces}")

    report = {
        "experiment": "EIS-LEAN-LSP-MCP-SINGLE-SERVER-CONCURRENCY-001",
        "started_utc": started_utc,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS",
        "inputs": {
            "lean_toolchain": "v4.36.0",
            "lean_lsp_mcp_version": "0.33.0",
            "lean_lsp_mcp_source_commit": "7932203d79db213852db215835bd79c943bb99b0",
            "leanclient_version": "0.13.2",
            "mcp_sdk_version": "2.2.0",
            "transport": "stdio",
            "mcp_server_processes": 1,
            "mcp_client_sessions": 1,
            "concurrent_tool_calls": 2,
        },
        "acceptance": {
            "single_mcp_worker_pid": next(iter(worker_pids)),
            "shared_lean_server_pid": next(iter(lean_pids)),
            "server_side_diagnostics_intervals_overlap": True,
            "overlap_ns": overlap_ns,
            "overlap_ms": overlap_ns / 1_000_000,
        },
        "diagnostics_traces": traces,
        "mcp_responses": responses,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        failure = {
            "experiment": "EIS-LEAN-LSP-MCP-SINGLE-SERVER-CONCURRENCY-001",
            "status": "FAIL",
            "failure_type": type(exc).__name__,
            "failure_message": str(exc),
        }
        report_path = Path(os.environ.get("EIS_MCP_REPORT", "mcp-single-server-report.json"))
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(failure, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
        raise
