#!/usr/bin/env python3
"""Reusable, documentation-only FlexCompute MCP ingestion operation.

Search results are treated as untrusted input. A result is fetched only when its
package, exact version, host, and canonical URL prefix match the checked-in
manifest. The fetch call always receives explicit package and version fields.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import platform
import re
import shutil
import traceback
from datetime import datetime, timezone
from importlib.metadata import version as installed_version
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "manifest.json"
OUT_DIR = Path("artifacts/eis-conductor-doc-ingestion")
DOC_DIR = OUT_DIR / "documents"
REPORT_PATH = OUT_DIR / "evidence.json"
SEARCH_TOOL = "search_flexcompute_docs"
FETCH_TOOL = "fetch_flexcompute_doc"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def schema_of(tool: object) -> dict:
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
                continue
    return {}


def text_content(result: object) -> str:
    return "\n".join(
        str(getattr(part, "text", ""))
        for part in (getattr(result, "content", None) or [])
        if getattr(part, "type", None) == "text"
    )


def collect_records(value: object, output: list[dict]) -> None:
    if isinstance(value, dict):
        fields = {str(k).lower(): v for k, v in value.items()}
        url = next((fields[k] for k in ("url", "doc_url", "page_url", "documentation_url")
                    if isinstance(fields.get(k), str) and fields[k].startswith("https://")), None)
        package = next((fields[k] for k in ("package", "project", "product")
                        if isinstance(fields.get(k), str) and fields[k].strip()), None)
        version = next((fields[k] for k in ("version", "doc_version", "package_version")
                        if isinstance(fields.get(k), str) and fields[k].strip()), None)
        # Some server result records omit package; infer it only from the canonical
        # /projects/<package>/ path, then still enforce the manifest allowlist.
        if url and not package:
            match = re.search(r"/projects/([^/]+)/", url)
            package = match.group(1) if match else None
        if url and package and version:
            output.append({"url": url.rstrip(".,;:)]}"), "package": package, "version": version})
        for child in value.values():
            collect_records(child, output)
    elif isinstance(value, list):
        for child in value:
            collect_records(child, output)


def extract_records(result: object) -> list[dict]:
    records: list[dict] = []
    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        collect_records(structured, records)
    raw = text_content(result)
    try:
        collect_records(json.loads(raw), records)
    except (json.JSONDecodeError, TypeError):
        pass
    unique: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    for item in records:
        key = (item["url"], item["package"], item["version"])
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def validate_record(record: dict, manifest: dict) -> None:
    parsed = urlparse(record["url"])
    if parsed.scheme != "https":
        raise ValueError("Documentation URL must use HTTPS")
    if parsed.hostname != manifest["allowed_documentation_host"]:
        raise ValueError("Documentation host is not allowlisted")
    if not record["url"].startswith(manifest["required_url_prefix"]):
        raise ValueError("Documentation URL is outside the pinned version prefix")
    if record["package"] != manifest["package"]:
        raise ValueError("Search result package does not match manifest")
    if record["version"] != manifest["version"]:
        raise ValueError("Search result version does not match manifest")


def safe_document_name(url: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", urlparse(url).path.rsplit("/", 1)[-1]).strip("-")[:48]
    return f"{slug or 'document'}-{hashlib.sha256(url.encode()).hexdigest()[:12]}.txt"


def load_manifest() -> tuple[dict, str]:
    raw = MANIFEST_PATH.read_bytes()
    return json.loads(raw), sha256_bytes(raw)


async def execute(manifest: dict, manifest_sha256: str) -> dict:
    # Keep protocol dependencies lazy so pure provenance tests run offline.
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client
    endpoint = manifest["endpoint"]
    executable = shutil.which("tidy3d-mcp")
    if not os.environ.get("SIMCLOUD_APIKEY"):
        raise RuntimeError("Required repository credential is unavailable")
    if not executable:
        raise RuntimeError("Pinned tidy3d-mcp executable was not found")
    env = os.environ.copy()
    env["TIDY3D_MCP_REMOTE_URL"] = endpoint
    params = StdioServerParameters(command=executable, args=[], env=env)

    evidence = {
        "schema": "eis.conductor.documentation-ingestion.evidence.v1",
        "experiment": manifest["experiment"],
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "endpoint": endpoint,
        "python_version": platform.python_version(),
        "mcp_sdk_version": installed_version("mcp"),
        "tidy3d_mcp_version": installed_version("tidy3d-mcp"),
        "manifest_sha256": manifest_sha256,
        "manifest": manifest,
        "side_effects": {
            "simulation_submitted": False,
            "feedback_submitted": False,
            "flexcredits_spent": 0
        },
        "tool_calls": [],
        "documents": []
    }

    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            initialized = await asyncio.wait_for(session.initialize(), timeout=60)
            listed = await asyncio.wait_for(session.list_tools(), timeout=60)
            tools = {tool.name: tool for tool in listed.tools}
            evidence["mcp_protocol_version"] = str(initialized.protocolVersion)
            if SEARCH_TOOL not in tools or FETCH_TOOL not in tools:
                raise RuntimeError("Required documentation tools were not discovered")

            search_schema = schema_of(tools[SEARCH_TOOL])
            fetch_schema = schema_of(tools[FETCH_TOOL])
            search_props = search_schema.get("properties") or {}
            fetch_props = fetch_schema.get("properties") or {}
            evidence["tool_schemas"] = {
                SEARCH_TOOL: {
                    "fields": sorted(search_props),
                    "sha256": sha256_bytes(canonical_json(search_schema))
                },
                FETCH_TOOL: {
                    "fields": sorted(fetch_props),
                    "sha256": sha256_bytes(canonical_json(fetch_schema))
                }
            }
            search_field = "query_or_queries" if "query_or_queries" in search_props else None
            if not search_field:
                raise RuntimeError("Search tool schema lacks query_or_queries")
            for required in ("url", "package", "version"):
                if required not in fetch_props:
                    raise RuntimeError(f"Fetch tool schema lacks required field: {required}")

            search_args = {search_field: manifest["search_query"]}
            if "package" in search_props:
                search_args["package"] = manifest["package"]
            if "max_results" in search_props:
                search_args["max_results"] = 10
            search = await asyncio.wait_for(
                session.call_tool(SEARCH_TOOL, arguments=search_args), timeout=90
            )
            evidence["tool_calls"].append({
                "tool": SEARCH_TOOL,
                "arguments": search_args,
                "is_error": bool(getattr(search, "isError", False))
            })
            if getattr(search, "isError", False):
                raise RuntimeError("Documentation search returned an MCP error")

            candidates = extract_records(search)
            accepted = []
            rejected = []
            for record in candidates:
                try:
                    validate_record(record, manifest)
                    accepted.append(record)
                except ValueError as exc:
                    rejected.append({"record": record, "reason": str(exc)})
            evidence["search_candidates_seen"] = len(candidates)
            evidence["search_candidates_rejected"] = rejected
            if len(accepted) < manifest["minimum_successful_fetches"]:
                raise RuntimeError("Insufficient search results matched pinned provenance constraints")

            DOC_DIR.mkdir(parents=True, exist_ok=True)
            for record in accepted[:manifest["max_fetches"]]:
                args = {
                    "url": record["url"],
                    "package": manifest["package"],
                    "version": manifest["version"]
                }
                fetched = await asyncio.wait_for(
                    session.call_tool(FETCH_TOOL, arguments=args), timeout=90
                )
                call_error = bool(getattr(fetched, "isError", False))
                body = text_content(fetched)
                if not body:
                    structured = getattr(fetched, "structuredContent", None)
                    body = json.dumps(structured, ensure_ascii=False, indent=2) if structured is not None else ""
                body_bytes = body.encode("utf-8")
                doc_name = safe_document_name(record["url"])
                doc_path = DOC_DIR / doc_name
                if not call_error and body:
                    doc_path.write_bytes(body_bytes)
                evidence["tool_calls"].append({
                    "tool": FETCH_TOOL,
                    "arguments": args,
                    "is_error": call_error
                })
                evidence["documents"].append({
                    **record,
                    "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
                    "is_error": call_error,
                    "body_present": bool(body),
                    "body_characters": len(body),
                    "body_sha256": sha256_bytes(body_bytes) if body else None,
                    "artifact_path": str(doc_path) if not call_error and body else None
                })

    good = [doc for doc in evidence["documents"]
            if not doc["is_error"] and doc["body_present"] and doc["body_characters"] >= 100]
    evidence["successful_document_count"] = len(good)
    evidence["outcome_code"] = (
        "CONDUCTOR_DOC_INGESTION_SUCCEEDED"
        if len(good) >= manifest["minimum_successful_fetches"]
        else "CONDUCTOR_DOC_INGESTION_INSUFFICIENT_DOCUMENTS"
    )
    evidence["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
    return evidence


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest, manifest_hash = load_manifest()
    try:
        evidence = asyncio.run(execute(manifest, manifest_hash))
        code = 0 if evidence["outcome_code"] == "CONDUCTOR_DOC_INGESTION_SUCCEEDED" else 1
    except Exception as exc:
        evidence = {
            "schema": "eis.conductor.documentation-ingestion.evidence.v1",
            "experiment": manifest["experiment"],
            "started_at_utc": datetime.now(timezone.utc).isoformat(),
            "manifest_sha256": manifest_hash,
            "outcome_code": "CONDUCTOR_DOC_INGESTION_FAILED",
            "failure_type": type(exc).__name__,
            "failure_message": str(exc)[:500],
            "failure_traceback": "".join(traceback.format_exception(exc))[-5000:],
            "side_effects": {
                "simulation_submitted": False,
                "feedback_submitted": False,
                "flexcredits_spent": 0
            }
        }
        code = 1
    REPORT_PATH.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("EIS_OUTCOME_CODE=" + evidence["outcome_code"])
    print("EIS_EVIDENCE_PATH=" + str(REPORT_PATH))
    print("SIMULATION_SUBMITTED=false")
    print("FEEDBACK_SUBMITTED=false")
    print("FLEXCREDITS_SPENT=0")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
