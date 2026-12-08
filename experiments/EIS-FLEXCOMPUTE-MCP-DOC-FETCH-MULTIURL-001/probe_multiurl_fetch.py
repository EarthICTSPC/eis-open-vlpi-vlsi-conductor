#!/usr/bin/env python3
"""Documentation-only FlexCompute MCP search and multi-URL fetch experiment.

The fetch package and version are taken only from each corresponding search result.
No simulation, feedback submission, or other state-changing tool is called.
"""
import asyncio
import hashlib
import json
import os
import platform
import re
import shutil
from datetime import datetime, timezone
from importlib.metadata import version as package_version
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

ENDPOINT = "https://flexagent.simulation.cloud/mcp"
RUNTIME_VERSION = "0.16.12"
QUERY = "Tidy3D ModeSource documentation"
MAX_FETCHES = 4
REPORT = Path("artifacts/flexcompute-mcp-multiurl-doc-fetch.json")
SEARCH_TOOL = "search_flexcompute_docs"
FETCH_TOOL = "fetch_flexcompute_doc"


def schema(tool):
    value = getattr(tool, "inputSchema", None) or getattr(tool, "input_schema", None)
    if isinstance(value, dict):
        return value
    dump = getattr(tool, "model_dump", None)
    if callable(dump):
        for by_alias in (True, False):
            try:
                data = dump(by_alias=by_alias)
                candidate = data.get("inputSchema") or data.get("input_schema")
                if isinstance(candidate, dict):
                    return candidate
            except Exception:
                pass
    return {}


def text_content(result):
    return "\n".join(
        str(getattr(part, "text", ""))
        for part in (getattr(result, "content", None) or [])
        if getattr(part, "type", None) == "text"
    )


def collect_records(value, output):
    if isinstance(value, dict):
        lowered = {str(k).lower(): v for k, v in value.items()}
        url = next((lowered[k] for k in ("url", "doc_url", "page_url", "documentation_url")
                    if isinstance(lowered.get(k), str) and lowered[k].startswith("http")), None)
        package = next((lowered[k] for k in ("package", "project", "product")
                        if isinstance(lowered.get(k), str) and lowered[k].strip()), None)
        version = next((lowered[k] for k in ("version", "doc_version", "package_version")
                        if isinstance(lowered.get(k), str) and lowered[k].strip()), None)
        if url and version:
            # Search results identify the documentation project in the canonical URL path.
            if not package:
                match = re.search(r"/projects/([^/]+)/", url)
                package = match.group(1) if match else None
            if package:
                output.append({"url": url.rstrip(".,;:)]}"), "package": package, "version": version})
        for child in value.values():
            collect_records(child, output)
    elif isinstance(value, list):
        for child in value:
            collect_records(child, output)


def extract_search_records(result):
    records = []
    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        collect_records(structured, records)
    # The server may expose structured results only through the serialized text block.
    raw_text = text_content(result)
    try:
        collect_records(json.loads(raw_text), records)
    except (json.JSONDecodeError, TypeError):
        pass
    unique = []
    seen = set()
    for item in records:
        key = (item["url"], item["package"], item["version"])
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def main_args(tool_schema, required_names):
    props = tool_schema.get("properties") or {}
    required = tool_schema.get("required") or []
    missing = [name for name in required_names if name not in props]
    if missing:
        raise ValueError("Required fetch fields absent from advertised schema: " + ",".join(missing))
    return props, required


async def run_probe():
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "experiment": "EIS-FLEXCOMPUTE-MCP-DOC-FETCH-MULTIURL-001",
        "endpoint": ENDPOINT,
        "python_version": platform.python_version(),
        "mcp_sdk_version": package_version("mcp"),
        "tidy3d_mcp_version": RUNTIME_VERSION,
        "search_query": QUERY,
        "simulation_submitted": False,
        "flexcredits_spent": 0,
        "feedback_submitted": False,
        "tool_calls_made": 0,
        "fetch_calls_made": 0,
        "fetched_documents": [],
    }
    key = os.environ.get("SIMCLOUD_APIKEY")
    executable = shutil.which("tidy3d-mcp")
    if not key or not executable:
        report["outcome_code"] = "CREDENTIAL_OR_RUNTIME_MISSING"
        return report
    env = os.environ.copy()
    env["TIDY3D_MCP_REMOTE_URL"] = ENDPOINT
    env["SIMCLOUD_APIKEY"] = key
    params = StdioServerParameters(command=executable, args=[], env=env)
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            initialized = await asyncio.wait_for(session.initialize(), timeout=60)
            listed = await asyncio.wait_for(session.list_tools(), timeout=60)
            tools = {item.name: item for item in listed.tools}
            report["protocol_version"] = str(initialized.protocolVersion)
            report["discovered_tools"] = sorted(tools)
            if SEARCH_TOOL not in tools or FETCH_TOOL not in tools:
                report["outcome_code"] = "DOC_TOOLS_NOT_DISCOVERED"
                return report
            search_schema = schema(tools[SEARCH_TOOL])
            fetch_schema = schema(tools[FETCH_TOOL])
            report["fetch_schema_fields"] = sorted((fetch_schema.get("properties") or {}).keys())
            search_props = search_schema.get("properties") or {}
            report["search_schema_fields"] = sorted(search_props)
            search_arg = "query_or_queries" if "query_or_queries" in search_props else None
            if not search_arg:
                report["outcome_code"] = "SEARCH_SCHEMA_UNRESOLVED"
                report["search_schema_properties"] = search_props
                return report
            report["search_argument_selected"] = search_arg
            search_arguments = {search_arg: QUERY}
            if "package" in search_props:
                search_arguments["package"] = "tidy3d"
            if "max_results" in search_props:
                search_arguments["max_results"] = 10
            search_result = await asyncio.wait_for(
                session.call_tool(SEARCH_TOOL, arguments=search_arguments), timeout=90)
            report["tool_calls_made"] += 1
            report["search_is_error"] = bool(getattr(search_result, "isError", False))
            report["search_response_chars"] = len(text_content(search_result))
            raw_structured = getattr(search_result, "structuredContent", None)
            report["search_structured_result_count"] = (
                len(raw_structured.get("result", []))
                if isinstance(raw_structured, dict) and isinstance(raw_structured.get("result"), list)
                else None
            )
            records = extract_search_records(search_result)
            report["search_result_records_with_package_version"] = records
            if report["search_is_error"]:
                report["outcome_code"] = "DOC_SEARCH_ERROR"
                return report
            if not records:
                report["outcome_code"] = "SEARCH_RESULTS_MISSING_EXPLICIT_PACKAGE_VERSION"
                return report

            fetch_props, _ = main_args(fetch_schema, ["url", "package", "version"])
            for record in records[:MAX_FETCHES]:
                args = {
                    "url": record["url"],
                    "package": record["package"],
                    "version": record["version"],
                }
                # Validate argument types against the advertised input schema.
                invalid = [name for name, value in args.items()
                           if fetch_props[name].get("type") not in (None, "string")
                           or not isinstance(value, str)]
                if invalid:
                    report["outcome_code"] = "FETCH_SCHEMA_TYPE_MISMATCH"
                    report["schema_type_mismatch"] = invalid
                    return report
                try:
                    fetched = await asyncio.wait_for(
                        session.call_tool(FETCH_TOOL, arguments=args), timeout=90)
                    report["tool_calls_made"] += 1
                    report["fetch_calls_made"] += 1
                    body = text_content(fetched)
                    structured = getattr(fetched, "structuredContent", None)
                    structured_text = json.dumps(structured, ensure_ascii=False, default=str) if structured is not None else ""
                    combined = body + structured_text
                    report["fetched_documents"].append({
                        "url": record["url"],
                        "package": record["package"],
                        "version": record["version"],
                        "is_error": bool(getattr(fetched, "isError", False)),
                        "response_chars": len(combined),
                        "response_sha256": hashlib.sha256(combined.encode("utf-8")).hexdigest(),
                        "structured_content_type": type(structured).__name__ if structured is not None else None,
                        "structured_content_keys": sorted(structured.keys()) if isinstance(structured, dict) else [],
                        "response_preview": combined[:350],
                    })
                except Exception as exc:
                    report["fetched_documents"].append({
                        "url": record["url"], "package": record["package"],
                        "version": record["version"], "call_exception": type(exc).__name__,
                        "error": str(exc)[:250],
                    })
            good = [item for item in report["fetched_documents"]
                    if not item.get("is_error") and item.get("response_chars", 0) >= 100]
            report["outcome_code"] = (
                "MULTIURL_DOC_FETCH_SUCCEEDED" if len(good) >= 2
                else "SINGLE_DOC_FETCH_SUCCEEDED" if len(good) == 1
                else "DOC_FETCHES_DID_NOT_RETURN_DOCUMENT_BODIES"
            )
            return report


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = asyncio.run(run_probe())
    except Exception as exc:
        result = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "experiment": "EIS-FLEXCOMPUTE-MCP-DOC-FETCH-MULTIURL-001",
            "outcome_code": "PROBE_HARNESS_FAILED",
            "exception_type": type(exc).__name__,
            "error": str(exc)[:500],
            "simulation_submitted": False,
            "flexcredits_spent": 0,
            "feedback_submitted": False,
        }
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for key in ("outcome_code", "protocol_version", "tool_calls_made", "fetch_calls_made",
                "search_response_chars", "search_is_error", "search_argument_selected"):
        if key in result:
            print(f"EIS_{key.upper()}={result[key]}")
    if result.get("search_schema_fields") is not None:
        print("EIS_SEARCH_SCHEMA_FIELDS=" + json.dumps(result["search_schema_fields"]))
    if result.get("fetch_schema_fields") is not None:
        print("EIS_FETCH_SCHEMA_FIELDS=" + json.dumps(result["fetch_schema_fields"]))
    if result.get("search_structured_result_count") is not None:
        print("EIS_SEARCH_STRUCTURED_RESULT_COUNT=" + str(result["search_structured_result_count"]))
    print("EIS_FETCHED_DOCUMENTS=" + json.dumps(result.get("fetched_documents", [])))
    print("SIMULATION_SUBMITTED=false")
    print("FLEXCREDITS_SPENT=0")
    print("FEEDBACK_SUBMITTED=false")
    return 0 if result.get("outcome_code") in (
        "MULTIURL_DOC_FETCH_SUCCEEDED", "SINGLE_DOC_FETCH_SUCCEEDED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
