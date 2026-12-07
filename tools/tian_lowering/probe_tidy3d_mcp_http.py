#!/usr/bin/env python3
"""Authenticated, non-executing MCP Streamable HTTP handshake probe.

Performs initialize, notifications/initialized, and tools/list only.
Never invokes a tool, submits a simulation, or prints/stores the API key.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from mcp.types import LATEST_PROTOCOL_VERSION

DEFAULT_ENDPOINT = "https://flexagent.simulation.cloud/"
TIMEOUT = httpx.Timeout(20.0, connect=8.0)


def safe_text(value: str, token: str) -> str:
    value = value.replace(token, "[REDACTED]") if token else value
    value = re.sub(r"(?i)(bearer\s+)[^\s,;\"']+", r"\1[REDACTED]", value)
    return value[:1600]


def parse_rpc_response(response: httpx.Response, token: str) -> dict:
    body = response.text
    content_type = response.headers.get("content-type", "")
    if "text/event-stream" in content_type.lower():
        data_lines = [
            line[5:].strip()
            for line in body.splitlines()
            if line.startswith("data:")
        ]
        for item in reversed(data_lines):
            try:
                parsed = json.loads(item)
                if isinstance(parsed, dict):
                    return {"json": parsed}
            except json.JSONDecodeError:
                continue
        return {"body_excerpt": safe_text(body, token)}
    try:
        parsed = response.json()
        return {"json": parsed} if isinstance(parsed, dict) else {
            "body_excerpt": safe_text(body, token)
        }
    except (ValueError, json.JSONDecodeError):
        return {"body_excerpt": safe_text(body, token)}


async def main() -> int:
    token = os.environ.get("SIMCLOUD_APIKEY", "").strip()
    endpoint = os.environ.get("TIDY3D_MCP_REMOTE_URL", DEFAULT_ENDPOINT).strip()
    parts = urlsplit(endpoint)
    result = {
        "classification": "AUTHENTICATED_MCP_STREAMABLE_HTTP_HANDSHAKE_ONLY",
        "endpoint_origin": f"{parts.scheme}://{parts.netloc}" if parts.scheme and parts.netloc else "INVALID",
        "endpoint_path": parts.path or "/",
        "tidy3d_mcp_protocol_version_requested": LATEST_PROTOCOL_VERSION,
        "credential_present": bool(token),
        "credential_value_recorded": False,
        "initialize_http_status": None,
        "initialize_content_type": None,
        "initialize_response": None,
        "session_id_present": False,
        "negotiated_protocol_version": None,
        "initialized_notification_http_status": None,
        "tools_list_http_status": None,
        "tools_list_response": None,
        "tools_list_count": 0,
        "tool_invocations": 0,
        "cloud_tasks_created": 0,
        "flexcompute_credits_spent": 0,
    }
    if not token:
        result["status"] = "BLOCKED_CREDENTIAL_REQUIRED"
    elif parts.scheme != "https" or not parts.netloc:
        result["status"] = "INVALID_ENDPOINT_URL"
    else:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "EIS-Conductor-MCP-Handshake-Probe/0.1",
        }
        async with httpx.AsyncClient(
            timeout=TIMEOUT, follow_redirects=True, headers=headers
        ) as client:
            try:
                init = await client.post(
                    endpoint,
                    json={
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {
                            "protocolVersion": LATEST_PROTOCOL_VERSION,
                            "capabilities": {},
                            "clientInfo": {
                                "name": "eis-conductor-handshake-probe",
                                "version": "0.1.0",
                            },
                        },
                    },
                )
                result["initialize_http_status"] = init.status_code
                result["initialize_content_type"] = init.headers.get("content-type")
                result["initialize_response"] = parse_rpc_response(init, token)
                session_id = init.headers.get("mcp-session-id")
                result["session_id_present"] = bool(session_id)
                rpc = result["initialize_response"].get("json", {})
                rpc_result = rpc.get("result", {}) if isinstance(rpc, dict) else {}
                negotiated = rpc_result.get("protocolVersion") if isinstance(rpc_result, dict) else None
                result["negotiated_protocol_version"] = negotiated

                if init.is_success and isinstance(rpc_result, dict) and negotiated:
                    session_headers = dict(headers)
                    session_headers["MCP-Protocol-Version"] = negotiated
                    if session_id:
                        session_headers["MCP-Session-Id"] = session_id
                    initialized = await client.post(
                        endpoint,
                        headers=session_headers,
                        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
                    )
                    result["initialized_notification_http_status"] = initialized.status_code
                    if initialized.is_success or initialized.status_code == 202:
                        listed = await client.post(
                            endpoint,
                            headers=session_headers,
                            json={
                                "jsonrpc": "2.0",
                                "id": 2,
                                "method": "tools/list",
                                "params": {},
                            },
                        )
                        result["tools_list_http_status"] = listed.status_code
                        parsed = parse_rpc_response(listed, token)
                        result["tools_list_response"] = parsed
                        payload = parsed.get("json", {})
                        list_result = payload.get("result", {}) if isinstance(payload, dict) else {}
                        tools = list_result.get("tools", []) if isinstance(list_result, dict) else []
                        result["tools_list_count"] = len(tools) if isinstance(tools, list) else 0

                if result["tools_list_count"] > 0:
                    result["status"] = "AUTHENTICATED_MCP_HANDSHAKE_AND_TOOLS_LIST_SUCCEEDED"
                elif init.status_code in (401, 403):
                    result["status"] = "AUTH_REJECTED"
                elif init.status_code == 404:
                    result["status"] = "ENDPOINT_PATH_NOT_FOUND"
                elif init.status_code == 405:
                    result["status"] = "ENDPOINT_METHOD_NOT_ALLOWED"
                elif not init.is_success:
                    result["status"] = "INITIALIZE_HTTP_FAILED"
                elif not result["negotiated_protocol_version"]:
                    result["status"] = "INITIALIZE_RESPONSE_NOT_MCP"
                elif result["tools_list_http_status"] is not None and result["tools_list_http_status"] >= 400:
                    result["status"] = "TOOLS_LIST_HTTP_FAILED"
                else:
                    result["status"] = "INITIALIZED_BUT_ZERO_TOOLS"
            except httpx.TimeoutException as exc:
                result["status"] = "HTTP_TIMEOUT"
                result["error_type"] = type(exc).__name__
            except httpx.HTTPError as exc:
                result["status"] = "HTTP_TRANSPORT_ERROR"
                result["error_type"] = type(exc).__name__
                result["error"] = safe_text(str(exc), token)

    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/tidy3d_mcp_http_handshake.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
