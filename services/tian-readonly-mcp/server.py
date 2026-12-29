#!/usr/bin/env python3
"""EIS Tian read-only MCP service.

Serves the six-tool EIS contract over stdio (local) or Streamable HTTP (remote).
The server exposes only allowlisted repository artifacts. It does not fetch
arbitrary URLs, write files, accept provider results, or issue EIS verdicts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from importlib.metadata import PackageNotFoundError, version as package_version
from pathlib import Path
from typing import Literal

from mcp.server import MCPServer

ROOT = Path(__file__).resolve().parents[2]
SERVICE_ID = "eis.service.tian.readonly"
ENDPOINT_ID = "EIS-TIAN-READONLY-MCP-ENDPOINT-001"
CONTRACT_ID = "EIS-TIAN-READONLY-MCP-SERVICE-001"
CONTRACT_VERSION = "0.1.0"
TOOLS = [
    "eis_tian_describe_service",
    "eis_tian_get_assignment",
    "eis_tian_get_source_manifest",
    "eis_tian_get_source_document",
    "eis_tian_get_operator_boundary",
    "eis_tian_get_output_contract",
]
ASSIGNMENT_PATH = "docs/specialists/assignments/EIS-TIAN-PHYSICS-TRANSCRIPTION-001.md"
MANIFEST_PATH = "research/sources/EIS-TIAN-SOURCE-PACKET-001.json"
BOUNDARY_PATH = "docs/architecture/EIS-KKA-OPERATOR-BOUNDARY-001.md"
OUTPUT_CONTRACT_PATH = "docs/specialists/EIS-TIAN-PHYSICS-TRANSCRIPTION-OUTPUT-CONTRACT-001.json"
SOURCE_IDS = {
    "TIAN-SRC-2025-MAIN",
    "TIAN-SRC-2025-SI",
    "TIAN-SRC-2023-MAIN",
    "TIAN-SRC-2023-SI",
}


def _read_allowlisted(relative_path: str) -> bytes:
    """Read a compile-time allowlisted repo path; never accepts caller paths."""
    path = (ROOT / relative_path).resolve()
    if ROOT.resolve() not in path.parents:
        raise RuntimeError("allowlisted_path_escape")
    return path.read_bytes()


def _digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _mcp_sdk_version() -> str:
    try:
        return package_version("mcp")
    except PackageNotFoundError:
        return "UNKNOWN"


def _text_artifact(relative_path: str, artifact_id: str) -> dict:
    raw = _read_allowlisted(relative_path)
    return {
        "artifact_id": artifact_id,
        "path": relative_path,
        "media_type": "text/markdown" if relative_path.endswith(".md") else "application/json",
        "byte_count": len(raw),
        "sha256": _digest(raw),
        "content": raw.decode("utf-8"),
    }


def _json_artifact(relative_path: str) -> tuple[dict, bytes]:
    raw = _read_allowlisted(relative_path)
    return json.loads(raw.decode("utf-8")), raw


mcp = MCPServer(
    "EIS Tian Read-only Specialist Context",
    instructions=(
        "One shared read-only EIS Tian research context service. "
        "All six tools are read-only. No source bytes are available until "
        "publisher PDFs and supplementary files are acquired, hashed and reviewed."
    ),
)


@mcp.tool()
def eis_tian_describe_service() -> dict:
    """Describe the shared service identity, revision, tools and read-only authority."""
    return {
        "service_id": SERVICE_ID,
        "endpoint_id": ENDPOINT_ID,
        "contract_id": CONTRACT_ID,
        "contract_version": CONTRACT_VERSION,
        "deployment_revision": os.environ.get("EIS_DEPLOYMENT_REVISION", "LOCAL_UNPINNED"),
        "deployment_status": os.environ.get("EIS_DEPLOYMENT_STATUS", "LOCAL_NOT_DEPLOYED"),
        "mcp_sdk": "official-python-sdk",
        "mcp_sdk_version": _mcp_sdk_version(),
        "tools": TOOLS,
        "authority": {
            "read_only": True,
            "may_accept_results": False,
            "may_mutate_repository": False,
            "may_issue_eis_acceptance": False,
        },
    }


@mcp.tool()
def eis_tian_get_assignment() -> dict:
    """Return the canonical Tian physics transcription assignment and its exact digest."""
    return _text_artifact(
        ASSIGNMENT_PATH,
        "EIS-TIAN-PHYSICS-TRANSCRIPTION-001",
    )


@mcp.tool()
def eis_tian_get_source_manifest() -> dict:
    """Return the source packet manifest, digest and explicit custody status."""
    manifest, raw = _json_artifact(MANIFEST_PATH)
    return {
        "manifest_id": manifest["manifest_id"],
        "version": manifest["version"],
        "status": manifest["status"],
        "byte_count": len(raw),
        "sha256": _digest(raw),
        "manifest": manifest,
        "dispatch_allowed": manifest["status"] == "BYTES_ACQUIRED_HASHED_LICENCE_REVIEWED",
    }


@mcp.tool()
def eis_tian_get_source_document(
    source_id: Literal[
        "TIAN-SRC-2025-MAIN",
        "TIAN-SRC-2025-SI",
        "TIAN-SRC-2023-MAIN",
        "TIAN-SRC-2023-SI",
    ],
) -> dict:
    """Return metadata for one allowlisted publisher source; never fetch arbitrary URLs."""
    manifest, _ = _json_artifact(MANIFEST_PATH)
    entry = next((item for item in manifest["sources"] if item.get("source_id") == source_id), None)
    if source_id not in SOURCE_IDS or entry is None:
        raise ValueError("source_id_not_allowlisted")
    if not entry.get("sha256"):
        return {
            "source_id": source_id,
            "status": "BLOCKED_BYTES_NOT_ACQUIRED",
            "media_type": "application/pdf",
            "byte_count": None,
            "sha256": None,
            "publisher_url": entry.get("publisher_pdf_url") or entry.get("publisher_download_url"),
            "license_review": entry.get("license_review", "UNKNOWN"),
            "content": None,
            "dispatch_allowed": False,
        }
    # Deliberately fail closed until an immutable local-byte registry is added.
    raise RuntimeError("manifest_claims_bytes_but_local_source_registry_is_not_implemented")


@mcp.tool()
def eis_tian_get_operator_boundary() -> dict:
    """Return the KKA physical-primitive versus attention-operator boundary."""
    return _text_artifact(
        BOUNDARY_PATH,
        "EIS-KKA-OPERATOR-BOUNDARY-001",
    )


@mcp.tool()
def eis_tian_get_output_contract() -> dict:
    """Return the required provider output contract and its exact digest."""
    raw = _read_allowlisted(OUTPUT_CONTRACT_PATH)
    parsed = json.loads(raw.decode("utf-8"))
    return {
        "contract_id": parsed["contract_id"],
        "version": parsed["version"],
        "path": OUTPUT_CONTRACT_PATH,
        "byte_count": len(raw),
        "sha256": _digest(raw),
        "contract": parsed,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.transport == "stdio":
        mcp.run()
    else:
        mcp.run(transport="streamable-http", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
