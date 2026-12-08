#!/usr/bin/env python3
"""No-simulation MCP initialize/tool-discovery probe for FlexCompute FlexAgent."""

import asyncio
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from importlib.metadata import version as package_version
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

ENDPOINT = "https://flexagent.simulation.cloud/mcp"
RUNTIME_VERSION = "0.16.12"
REPORT_PATH = Path("artifacts/flexcompute-mcp-probe.json")


async def probe() -> dict:
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "probe_name": "FlexCompute FlexAgent MCP initialize and list_tools",
        "endpoint": ENDPOINT,
        "tidy3d_mcp_version": RUNTIME_VERSION,
        "mcp_python_sdk_version": package_version("mcp"),
        "python_version": platform.python_version(),
        "simulation_submitted": False,
        "flexcredits_spent": 0,
        "tool_calls_made": 0,
    }

    api_key = os.environ.get("SIMCLOUD_APIKEY")
    if not api_key:
        report["outcome_code"] = "CREDENTIAL_MISSING"
        report["exception_type"] = None
        return report

    executable = shutil.which("tidy3d-mcp")
    if executable is None:
        report["outcome_code"] = "RUNTIME_EXECUTABLE_MISSING"
        report["exception_type"] = None
        return report

    child_env = os.environ.copy()
    child_env["TIDY3D_MCP_REMOTE_URL"] = ENDPOINT
    child_env["SIMCLOUD_APIKEY"] = api_key
    child_env["PYTHONUNBUFFERED"] = "1"

    params = StdioServerParameters(
        command=executable,
        args=[],
        env=child_env,
        stderr=subprocess.DEVNULL,
    )

    try:
        async with stdio_client(params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                init_result = await asyncio.wait_for(session.initialize(), timeout=60)
                tools_result = await asyncio.wait_for(session.list_tools(), timeout=60)
                tool_names = sorted(
                    str(tool.name) for tool in tools_result.tools
                    if getattr(tool, "name", None)
                )
                report.update({
                    "outcome_code": (
                        "MCP_INITIALIZED_TOOLS_DISCOVERED"
                        if tool_names else "MCP_INITIALIZED_NO_TOOLS"
                    ),
                    "exception_type": None,
                    "protocol_version": str(init_result.protocolVersion),
                    "tool_count": len(tool_names),
                    "tool_names": tool_names[:100],
                })
    except Exception as exc:
        report["outcome_code"] = "MCP_INITIALIZATION_OR_DISCOVERY_FAILED"
        report["exception_type"] = type(exc).__name__

    return report


def main() -> int:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = asyncio.run(probe())
    except Exception as exc:
        report = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "probe_name": "FlexCompute FlexAgent MCP initialize and list_tools",
            "endpoint": ENDPOINT,
            "outcome_code": "PROBE_HARNESS_FAILED",
            "exception_type": type(exc).__name__,
            "simulation_submitted": False,
            "flexcredits_spent": 0,
            "tool_calls_made": 0,
        }

    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("EIS_MCP_OUTCOME=" + report["outcome_code"])
    print("MCP_ENDPOINT=" + ENDPOINT)
    print("SIMULATION_SUBMITTED=false")
    print("FLEXCREDITS_SPENT=0")
    print("TOOL_CALLS_MADE=0")
    if "tool_count" in report:
        print("MCP_TOOL_COUNT=" + str(report["tool_count"]))
        print("MCP_TOOL_NAMES=" + ",".join(report.get("tool_names", [])))
    if report.get("exception_type"):
        print("EXCEPTION_TYPE=" + report["exception_type"])

    return 0 if report["outcome_code"] in {
        "MCP_INITIALIZED_TOOLS_DISCOVERED",
        "MCP_INITIALIZED_NO_TOOLS",
    } else 1


if __name__ == "__main__":
    raise SystemExit(main())
