#!/usr/bin/env python3
"""Discover Tidy3D MCP server tools over local stdio; invoke no tools or cloud jobs."""
from __future__ import annotations

import asyncio
import importlib
import importlib.metadata as metadata
import json
import os
import platform
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def entrypoint_code(module_name: str, attribute: str) -> str:
    return (
        "import importlib\n"
        f"obj = importlib.import_module({module_name!r})\n"
        f"parts = {attribute.split('.')!r}\n"
        "for part in parts:\n"
        "    obj = getattr(obj, part)\n"
        "result = obj()\n"
        "if hasattr(result, '__await__'):\n"
        "    import asyncio; asyncio.run(result)\n"
    )


async def main() -> int:
    dist = metadata.distribution("tidy3d-mcp")
    console_scripts = [
        ep for ep in dist.entry_points
        if ep.group == "console_scripts"
    ]
    candidates = []
    for ep in console_scripts:
        module_name, separator, attribute = ep.value.partition(":")
        if separator:
            candidates.append({
                "name": ep.name,
                "module": module_name,
                "attribute": attribute,
            })

    result = {
        "classification": "LOCAL_TIDY3D_MCP_TOOL_DISCOVERY_ONLY",
        "python": sys.version,
        "platform": platform.platform(),
        "tidy3d_mcp_version": dist.version,
        "mcp_sdk_version": metadata.version("mcp"),
        "fastmcp_version": metadata.version("fastmcp"),
        "console_script_candidates": candidates,
        "selected_server": None,
        "status": "NOT_STARTED",
        "api_key_present": bool(os.environ.get("SIMCLOUD_APIKEY")),
        "discovered_tool_count": 0,
        "discovered_tools": [],
        "tool_invocations": 0,
        "remote_connections": 0,
        "cloud_tasks_created": 0,
        "flexcompute_credits_spent": 0,
    }
    if not candidates:
        raise RuntimeError("tidy3d-mcp exposes no console_scripts entry point.")

    if not result["api_key_present"]:
        result["status"] = "BLOCKED_CREDENTIAL_REQUIRED"
        result["note"] = "Set the GitHub Actions secret TIDY3D_API_KEY to enable server startup and list_tools. No credential is present in this run."
        Path("artifacts").mkdir(exist_ok=True)
        Path("artifacts/tidy3d_mcp_discovery.json").write_text(
            json.dumps(result, indent=2) + "\\n", encoding="utf-8"
        )
        print(json.dumps(result, indent=2))
        return 0

    last_error = None
    for candidate in candidates:
        code = entrypoint_code(candidate["module"], candidate["attribute"])
        child_env = {\n            key: os.environ[key]\n            for key in ("SIMCLOUD_APIKEY", "PATH", "HOME", "TMPDIR", "TEMP", "TMP", "PYTHONPATH")\n            if key in os.environ\n        }\n        server = StdioServerParameters(command=sys.executable, args=["-c", code], env=child_env)
        try:
            async with stdio_client(server) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await asyncio.wait_for(session.initialize(), timeout=30)
                    response = await asyncio.wait_for(session.list_tools(), timeout=30)
                    result["selected_server"] = candidate
                    result["status"] = "DISCOVERY_SUCCEEDED"
                    result["discovered_tools"] = [
                        {"name": tool.name, "description": tool.description or ""}
                        for tool in response.tools
                    ]
                    result["discovered_tool_count"] = len(response.tools)
                    break
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"

    result["discovery_error"] = last_error
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/tidy3d_mcp_discovery.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))
    if result["selected_server"] is None:
        result["status"] = "SERVER_INITIALIZATION_FAILED"
        Path("artifacts").mkdir(exist_ok=True)
        Path("artifacts/tidy3d_mcp_discovery.json").write_text(
            json.dumps(result, indent=2) + "\\n", encoding="utf-8"
        )
        raise RuntimeError(f"Could not initialize Tidy3D MCP server: {last_error}")
    if result["discovered_tool_count"] == 0:
        raise RuntimeError("Tidy3D MCP server initialized but advertised zero tools.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
