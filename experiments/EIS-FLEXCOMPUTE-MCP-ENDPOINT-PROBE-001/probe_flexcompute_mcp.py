#!/usr/bin/env python3
"""Execute harmless FlexCompute documentation MCP tools; never submit simulations."""

import asyncio
import json
import os
import platform
import re
import shutil
import subprocess
from datetime import datetime, timezone
from importlib.metadata import version as package_version
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

ENDPOINT = "https://flexagent.simulation.cloud/mcp"
RUNTIME_VERSION = "0.16.12"
REPORT_PATH = Path("artifacts/flexcompute-mcp-docs-tool-probe.json")
SEARCH_TOOL = "search_flexcompute_docs"
FETCH_TOOL = "fetch_flexcompute_doc"
QUERY = "Tidy3D ModeSource documentation"


def schema_of(tool):
    schema = getattr(tool, "inputSchema", None) or {}
    return schema if isinstance(schema, dict) else {}


def string_argument(tool, candidates):
    schema = schema_of(tool)
    props = schema.get("properties") or {}
    required = schema.get("required") or []
    def accepts_string(prop):
        if prop.get("type") == "string":
            return True
        return any(option.get("type") == "string"
                   for option in (prop.get("anyOf") or []) if isinstance(option, dict))

    for name in candidates:
        if name in props and accepts_string(props[name]):
            return name
    for name in required:
        if accepts_string(props.get(name) or {}):
            return name
    for name, prop in props.items():
        if accepts_string(prop):
            return name
    raise ValueError("No suitable string argument in tool schema")


def result_text(result):
    pieces = []
    for item in getattr(result, "content", []) or []:
        if getattr(item, "type", None) == "text":
            pieces.append(str(getattr(item, "text", "")))
    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        pieces.append(json.dumps(structured, ensure_ascii=False, default=str))
    return "\\n".join(pieces)


def documentation_urls(text):
    found = re.findall(r"https?://\S+", text)
    urls = []
    for url in found:
        url = url.rstrip(".,;:)]}\\\"\\\'")
        if "docs.flexcompute.com" in url and url not in urls:
            urls.append(url)
    return urls


async def probe():
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "probe_name": "FlexCompute FlexAgent documentation MCP tool execution",
        "endpoint": ENDPOINT,
        "tidy3d_mcp_version": RUNTIME_VERSION,
        "mcp_python_sdk_version": package_version("mcp"),
        "python_version": platform.python_version(),
        "simulation_submitted": False,
        "flexcredits_spent": 0,
        "feedback_submitted": False,
        "tool_calls_made": 0,
    }
    api_key = os.environ.get("SIMCLOUD_APIKEY")
    if not api_key:
        report["outcome_code"] = "CREDENTIAL_MISSING"
        return report
    executable = shutil.which("tidy3d-mcp")
    if not executable:
        report["outcome_code"] = "RUNTIME_EXECUTABLE_MISSING"
        return report

    child_env = os.environ.copy()
    child_env["TIDY3D_MCP_REMOTE_URL"] = ENDPOINT
    child_env["SIMCLOUD_APIKEY"] = api_key
    child_env["PYTHONUNBUFFERED"] = "1"
    params = StdioServerParameters(command=executable, args=[], env=child_env,
                                   stderr=subprocess.DEVNULL)
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            init = await asyncio.wait_for(session.initialize(), timeout=60)
            listed = await asyncio.wait_for(session.list_tools(), timeout=60)
            by_name = {tool.name: tool for tool in listed.tools}
            report["protocol_version"] = str(init.protocolVersion)
            report["discovered_tools"] = sorted(by_name)
            report["tool_schemas"] = {name: schema_of(tool) for name, tool in by_name.items()
                                      if name in (SEARCH_TOOL, FETCH_TOOL)}
            if SEARCH_TOOL not in by_name or FETCH_TOOL not in by_name:
                report["outcome_code"] = "REQUIRED_DOC_TOOLS_NOT_DISCOVERED"
                return report

            search_tool = by_name[SEARCH_TOOL]
            try:
                search_arg = string_argument(search_tool, ["query_or_queries", "query", "search_query", "q", "keywords"])
            except Exception as exc:
                report["outcome_code"] = "TOOL_SCHEMA_ARGUMENT_UNRESOLVED"
                report["schema_error"] = str(exc)
                return report
            report["search_input_schema"] = schema_of(search_tool)
            search_args = {search_arg: QUERY}
            search_props = schema_of(search_tool).get("properties") or {}
            if "max_results" in search_props:
                search_args["max_results"] = 5
            if "exclude_from_query_analytics" in search_props:
                search_args["exclude_from_query_analytics"] = True
            search_result = await asyncio.wait_for(
                session.call_tool(SEARCH_TOOL, arguments=search_args), timeout=90
            )
            report["tool_calls_made"] += 1
            search_text = result_text(search_result)
            report["search_is_error"] = bool(getattr(search_result, "isError", False))
            report["search_response_chars"] = len(search_text)
            urls = documentation_urls(search_text)
            report["documentation_urls_found"] = urls[:10]
            if report["search_is_error"]:
                report["outcome_code"] = "DOC_SEARCH_TOOL_ERROR"
                return report
            if not urls:
                report["outcome_code"] = "DOC_SEARCH_SUCCEEDED_NO_FETCHABLE_URL"
                return report

            fetch_tool = by_name[FETCH_TOOL]
            try:
                fetch_arg = string_argument(fetch_tool, ["url", "doc_url", "page_url", "documentation_url"])
            except Exception as exc:
                report["outcome_code"] = "FETCH_SCHEMA_ARGUMENT_UNRESOLVED"
                report["schema_error"] = str(exc)
                return report
            report["fetch_input_schema"] = schema_of(fetch_tool)
            fetch_result = await asyncio.wait_for(
                session.call_tool(FETCH_TOOL, arguments={fetch_arg: urls[0]}), timeout=90
            )
            report["tool_calls_made"] += 1
            fetch_text = result_text(fetch_result)
            blocks = getattr(fetch_result, "content", []) or []
            report["fetch_content_blocks"] = [
                {
                    "type": getattr(item, "type", type(item).__name__),
                    "text_chars": len(getattr(item, "text", "") or ""),
                    "resource_uri": getattr(getattr(item, "resource", None), "uri", None),
                    "resource_text_chars": len(getattr(getattr(item, "resource", None), "text", "") or ""),
                    "mime_type": getattr(getattr(item, "resource", None), "mimeType", None),
                }
                for item in blocks
            ]
            structured = getattr(fetch_result, "structuredContent", None)
            report["fetch_structured_content_type"] = type(structured).__name__ if structured is not None else None
            if isinstance(structured, dict):
                report["fetch_structured_keys"] = sorted(structured.keys())
                report["fetch_structured_preview"] = json.dumps(structured, ensure_ascii=False, default=str)[:1000]
            report["fetch_is_error"] = bool(getattr(fetch_result, "isError", False))
            report["fetch_response_chars"] = len(fetch_text)
            report["fetch_response_preview"] = fetch_text[:500]
            report["fetched_url"] = urls[0]
            report["outcome_code"] = (
                "DOC_SEARCH_AND_FETCH_SUCCEEDED"
                if not report["fetch_is_error"] and len(fetch_text.strip()) >= 100
                else "DOC_FETCH_RETURNED_NO_DOCUMENT_BODY"
                if not report["fetch_is_error"]
                else "DOC_FETCH_TOOL_ERROR"
            )
            return report


def exception_details(exc):
    details = [{"type": type(exc).__name__, "message": str(exc)[:300]}]
    for child in getattr(exc, "exceptions", ()) or ():
        details.extend(exception_details(child))
    return details


def main():
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = asyncio.run(probe())
    except Exception as exc:
        report = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "probe_name": "FlexCompute FlexAgent documentation MCP tool execution",
            "endpoint": ENDPOINT,
            "outcome_code": "PROBE_HARNESS_FAILED",
            "exception_type": type(exc).__name__,
            "exception_details": exception_details(exc),
            "simulation_submitted": False,
            "flexcredits_spent": 0,
            "feedback_submitted": False,
            "tool_calls_made": 0,
        }
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
    for key in ("outcome_code", "protocol_version", "tool_calls_made",
                "search_is_error", "search_response_chars", "fetch_is_error",
                "fetch_response_chars", "fetched_url", "exception_type"):
        if key in report:
            print(f"EIS_{key.upper()}={report[key]}")
    if report.get("exception_details"):
        print("EIS_EXCEPTION_DETAILS=" + json.dumps(report["exception_details"]))
    print("SIMULATION_SUBMITTED=false")
    print("FLEXCREDITS_SPENT=0")
    print("FEEDBACK_SUBMITTED=false")
    print("DISCOVERED_TOOLS=" + ",".join(report.get("discovered_tools", [])))
    if report.get("tool_schemas"):
        print("TOOL_SCHEMAS=" + json.dumps(report["tool_schemas"]))
    if report.get("fetch_content_blocks") is not None:
        print("FETCH_CONTENT_BLOCKS=" + json.dumps(report["fetch_content_blocks"]))
    if report.get("fetch_structured_content_type") is not None:
        print("FETCH_STRUCTURED_CONTENT_TYPE=" + str(report["fetch_structured_content_type"]))
    if report.get("fetch_structured_preview") is not None:
        print("FETCH_STRUCTURED_PREVIEW=" + report["fetch_structured_preview"])
    return 0 if report.get("outcome_code") == "DOC_SEARCH_AND_FETCH_SUCCEEDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
