#!/usr/bin/env python3
"""Read-only structural/source inspection of installed tidy3d-mcp; no network or credentials."""
from __future__ import annotations

import ast
import importlib.metadata as metadata
from pathlib import Path
import json
import re

dist = metadata.distribution("tidy3d-mcp")
roots = [Path(p) for p in dist.files or [] if str(p).endswith(".py")]
report = {
    "package": "tidy3d-mcp",
    "version": dist.version,
    "entry_points": [
        {"name": ep.name, "value": ep.value}
        for ep in dist.entry_points if ep.group == "console_scripts"
    ],
    "source_files_scanned": 0,
    "remote_related_files": [],
    "remote_url_literals": [],
    "transport_imports": [],
    "credential_resolution_markers": [],
    "network_calls_or_sessions": [],
    "relevant_source_excerpts": [],
    "source_excerpt_limit_chars": 24000,
    "network_access_performed": False,
    "credential_read": False,
    "mcp_tools_invoked": 0,
    "cloud_tasks_created": 0,
    "flexcompute_credits_spent": 0,
}
patterns = re.compile(
    r"flexagent|REMOTE_URL|SIMCLOUD_APIKEY|streamablehttp|httpx|"
    r"ClientSession|tools/list|api.key|session terminated|remote unavailable",
    re.I,
)
secret_literal = re.compile(
    r'(?i)((?:api[_-]?key|access[_-]?token|authorization)\s*[:=]\s*["\'])([^"\']+)(["\'])'
)
excerpt_budget = report["source_excerpt_limit_chars"]

for rel in roots:
    path = Path(dist.locate_file(rel))
    if not path.is_file():
        continue
    report["source_files_scanned"] += 1
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
    except Exception:
        continue

    matches = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if any(x in alias.name.lower() for x in ("httpx", "mcp", "fastmcp", "http")):
                    report["transport_imports"].append({"file": rel.as_posix(), "module": alias.name})
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if any(x in module.lower() for x in ("httpx", "mcp", "fastmcp", "http")):
                report["transport_imports"].append({"file": rel.as_posix(), "module": module})
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            value = node.value
            if "flexagent" in value.lower() or "REMOTE_URL" in value or "SIMCLOUD_APIKEY" in value:
                report["remote_url_literals"].append({"file": rel.as_posix(), "literal": value[:240]})
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(x in node.name.lower() for x in ("remote", "connect", "client", "server", "tool")):
                matches.append(node.name)

    if patterns.search(source):
        report["remote_related_files"].append({
            "file": rel.as_posix(),
            "relevant_function_names": sorted(set(matches))[:80],
        })
        for marker in ("SIMCLOUD_APIKEY", "TIDY3D_MCP_REMOTE_URL", "REMOTE_MCP_URL", "streamablehttp_client"):
            if marker in source:
                report["credential_resolution_markers" if "KEY" in marker else "network_calls_or_sessions"].append(
                    {"file": rel.as_posix(), "marker": marker}
                )

        # Preserve bounded, line-numbered source context around remote/auth/session markers.
        lines = source.splitlines()
        hit_lines = [
            i for i, line in enumerate(lines)
            if patterns.search(line)
        ]
        ranges = []
        for hit in hit_lines:
            start, end = max(0, hit - 12), min(len(lines), hit + 13)
            if ranges and start <= ranges[-1][1]:
                ranges[-1] = (ranges[-1][0], max(ranges[-1][1], end))
            else:
                ranges.append((start, end))
        for start, end in ranges:
            if excerpt_budget <= 0:
                break
            excerpt = "\n".join(
                f"{i + 1}: {lines[i]}" for i in range(start, end)
            )
            excerpt = secret_literal.sub(r"\1[REDACTED]\3", excerpt)
            excerpt = excerpt[:excerpt_budget]
            if excerpt:
                report["relevant_source_excerpts"].append({
                    "file": rel.as_posix(),
                    "start_line": start + 1,
                    "end_line": end,
                    "source": excerpt,
                })
                excerpt_budget -= len(excerpt)

report["source_excerpt_chars_written"] = (
    report["source_excerpt_limit_chars"] - excerpt_budget
)
Path("artifacts").mkdir(exist_ok=True)
Path("artifacts/tidy3d_mcp_runtime_inspection.json").write_text(
    json.dumps(report, indent=2) + "\n", encoding="utf-8"
)
print(json.dumps(report, indent=2))
