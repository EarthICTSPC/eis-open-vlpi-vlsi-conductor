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
TRACE_DIR = Path(os.environ.get("EIS_MCP_TRACE_DIR", "mcp-traces")).resolve()
REPORT = Path(os.environ.get("EIS_MCP_REPORT", "mcp-concurrency-report.json")).resolve()
FILES = [
    "EISLeanclientSmoke/Good.lean",
    "EISLeanclientSmoke/GoodTwo.lean",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


async def open_server(stack: AsyncExitStack, trace_file: Path):
    env = os.environ.copy()
    env["EIS_MCP_TRACE_FILE"] = str(trace_file)
    env["LEAN_PROJECT_PATH"] = str(PROJECT)
    env["LEAN_LOG_LEVEL"] = "NONE"
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(BOOTSTRAP)],
        env=env,
        cwd=str(PROJECT),
    )
    read_stream, write_stream = await stack.enter_async_context(stdio_client(params))
    session = await stack.enter_async_context(ClientSession(read_stream, write_stream))
    await session.initialize()
    return session


async def main() -> None:
    started_utc = datetime.now(timezone.utc).isoformat()
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    trace_files = [TRACE_DIR / "server-a.jsonl", TRACE_DIR / "server-b.jsonl"]

    async with AsyncExitStack() as stack:
        sessions = [
            await open_server(stack, trace_files[0]),
            await open_server(stack, trace_files[1]),
        ]

        async def request(session, file_path):
            started = time.monotonic_ns()
            result = await session.call_tool(
                "lean_diagnostic_messages", {"file_path": file_path}
            )
            ended = time.monotonic_ns()
            return {
                "file_path": file_path,
                "mcp_call_started_monotonic_ns": started,
                "mcp_call_ended_monotonic_ns": ended,
                "is_error": bool(getattr(result, "isError", False)),
                "structured_content": getattr(result, "structuredContent", None),
                "text": [
                    getattr(item, "text", "")
                    for item in getattr(result, "content", [])
                    if getattr(item, "type", None) == "text"
                ],
            }

        responses = await asyncio.gather(
            request(sessions[0], FILES[0]),
            request(sessions[1], FILES[1]),
        )

    traces = []
    for trace_file in trace_files:
        require(trace_file.exists(), f"Missing server-side trace: {trace_file}")
        rows = [
            json.loads(line)
            for line in trace_file.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        matching = [row for row in rows if row["file_path"] in FILES]
        require(len(matching) == 1,
                f"Expected exactly one traced diagnostics call in {trace_file}, got {matching}")
        traces.extend(matching)

    worker_pids = {row["mcp_worker_pid"] for row in traces}
    lean_pids = {row["lean_server_pid"] for row in traces}
    overlap_start = max(row["started_monotonic_ns"] for row in traces)
    overlap_end = min(row["ended_monotonic_ns"] for row in traces)
    overlap_ns = max(0, overlap_end - overlap_start)

    require(all(not item["is_error"] for item in responses),
            f"At least one MCP diagnostics call failed: {responses}")
    require(len(worker_pids) == 2,
            f"Expected two MCP server worker processes, observed {sorted(worker_pids)}")
    require(len(lean_pids) == 2 and None not in lean_pids,
            f"Expected two distinct Lean server processes, observed {sorted(lean_pids)}")
    require(overlap_ns > 0,
            f"Server-side diagnostics intervals did not overlap: {traces}")

    report = {
        "experiment": "EIS-LEAN-LSP-MCP-CONCURRENCY-001",
        "started_utc": started_utc,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS",
        "inputs": {
            "lean_project": str(PROJECT),
            "lean_toolchain": "v4.36.0",
            "lean_lsp_mcp_version": "0.33.0",
            "lean_lsp_mcp_source_commit": "7932203d79db213852db215835bd79c943bb99b0",
            "leanclient_version": "0.13.2",
            "mcp_sdk_version": "2.2.0",
            "transport": "stdio",
            "independent_mcp_servers": 2,
        },
        "acceptance": {
            "distinct_mcp_worker_pids": sorted(worker_pids),
            "distinct_lean_server_pids": sorted(lean_pids),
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
            "experiment": "EIS-LEAN-LSP-MCP-CONCURRENCY-001",
            "status": "FAIL",
            "failure_type": type(exc).__name__,
            "failure_message": str(exc),
        }
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(failure, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
        raise
