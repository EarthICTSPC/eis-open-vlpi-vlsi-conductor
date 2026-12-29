from __future__ import annotations

import asyncio
import os
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

from mcp import Client

ROOT = Path(__file__).resolve().parents[2]
SERVER = ROOT / "services/tian-readonly-mcp/server.py"


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class TianReadOnlyMcpHttpTests(unittest.TestCase):
    def test_streamable_http_endpoint_lists_and_calls_tools(self):
        port = free_port()
        env = os.environ.copy()
        process = subprocess.Popen(
            [
                sys.executable,
                str(SERVER),
                "--transport",
                "streamable-http",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        url = f"http://127.0.0.1:{port}/mcp"

        async def exercise():
            last_error = None
            for _ in range(60):
                if process.poll() is not None:
                    raise AssertionError(
                        f"MCP server exited early: {process.stderr.read()}"
                    )
                try:
                    async with Client(url) as client:
                        listing = await client.list_tools()
                        self.assertEqual(len(listing.tools), 6)
                        result = await client.call_tool("eis_tian_describe_service", {})
                        self.assertFalse(result.is_error)
                        return
                except Exception as exc:
                    last_error = exc
                    await asyncio.sleep(0.1)
            raise AssertionError(f"Streamable HTTP MCP server did not become ready: {last_error}")

        try:
            asyncio.run(exercise())
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
