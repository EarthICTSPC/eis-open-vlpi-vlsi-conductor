from __future__ import annotations

import json
import os
import runpy
import time
from pathlib import Path

from leanclient.aio import AsyncLeanLSPClient

_original_diagnostics = AsyncLeanLSPClient.diagnostics


async def _traced_diagnostics(self, path, *args, **kwargs):
    started = time.monotonic_ns()
    try:
        return await _original_diagnostics(self, path, *args, **kwargs)
    finally:
        ended = time.monotonic_ns()
        transport = getattr(self, "_transport", None)
        process = getattr(transport, "_proc", None)
        record = {
            "mcp_worker_pid": os.getpid(),
            "lean_server_pid": getattr(process, "pid", None),
            "file_path": str(path),
            "started_monotonic_ns": started,
            "ended_monotonic_ns": ended,
            "duration_ns": ended - started,
        }
        trace_path = Path(os.environ["EIS_MCP_TRACE_FILE"])
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        with trace_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, sort_keys=True) + "\\n")


AsyncLeanLSPClient.diagnostics = _traced_diagnostics

from lean_lsp_mcp import main

if __name__ == "__main__":
    main()
