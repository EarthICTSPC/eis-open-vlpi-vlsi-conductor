#!/usr/bin/env python3
"""Offline, in-memory async MCP SDK v2 concurrency acceptance test."""

from __future__ import annotations

import asyncio
import importlib.metadata as metadata
import json
from pathlib import Path

from mcp import Client
from mcp.server import MCPServer


active = 0
max_active = 0


server = MCPServer("EIS async MCP probe")


@server.tool()
async def async_probe(delay_ms: int = 120) -> dict[str, int]:
    """Return a deterministic result after an asynchronous delay."""
    global active, max_active
    active += 1
    max_active = max(max_active, active)
    try:
        await asyncio.sleep(delay_ms / 1000)
        return {"completed": 1, "delay_ms": delay_ms}
    finally:
        active -= 1


async def main() -> None:
    global max_active
    async with Client(server) as client:
        results = await asyncio.gather(
            client.call_tool("async_probe", {"delay_ms": 120}),
            client.call_tool("async_probe", {"delay_ms": 120}),
        )

    if max_active < 2:
        raise RuntimeError(
            f"Expected overlapping async handlers; observed max_active={max_active}"
        )

    version = metadata.version("mcp")
    output = {
        "official_mcp_sdk": version,
        "transport": "in_memory",
        "handler_kind": "async def",
        "concurrent_calls": 2,
        "max_overlapping_handlers": max_active,
        "results_received": len(results),
        "remote_service_contacted": False,
        "credentials_used": False,
        "simulation_submitted": False,
        "async_concurrency_check": "PASS",
    }
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/async_mcp_results.json").write_text(
        json.dumps(output, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
