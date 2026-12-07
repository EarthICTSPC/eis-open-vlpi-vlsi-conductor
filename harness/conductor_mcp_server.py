"""MCP server for EIS-MCP-CONDUCTOR-INTERFACE-001.

The server is a reference interface only. It accepts inert requests and
returns submission receipts; it never executes or dispatches workloads.
"""
from starlette.requests import Request
from starlette.responses import JSONResponse
from mcp.server.fastmcp import FastMCP

from conductor_interface import ConductorInterface

mcp = FastMCP(
    "EIS CONDUCTOR Reference Interface",
    instructions=(
        "This is an experimental EIS CONDUCTOR interface reference. "
        "Workload submission creates an inert in-memory admission record only. "
        "Execution, remote dispatch, persistence, simulation, and physical "
        "qualification are disabled."
    ),
    host="127.0.0.1",
    port=8000,
)
state = ConductorInterface()


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    return JSONResponse({
        "status": "ok",
        "contract_id": "EIS-MCP-CONDUCTOR-INTERFACE-001",
        "execution_enabled": False,
    })


@mcp.tool()
def get_capabilities() -> dict:
    """Return interface capabilities and execution boundaries."""
    return state.get_capabilities()


@mcp.tool()
def submit_workload(manifest_digest: str, workload_class: str, idempotency_key: str) -> dict:
    """Admit an inert workload request. This does not execute or dispatch it."""
    return state.submit_workload(manifest_digest, workload_class, idempotency_key)


@mcp.tool()
def inspect_job(job_id: str) -> dict:
    """Inspect a previously admitted workload request."""
    return state.inspect_job(job_id)


@mcp.tool()
def cancel_job(job_id: str, reason: str) -> dict:
    """Cancel a queued request. No running work is managed by this reference."""
    return state.cancel_job(job_id, reason)


@mcp.tool()
def retrieve_evidence(job_id: str) -> dict:
    """Retrieve the admission receipt and explicit evidence limitations."""
    return state.retrieve_evidence(job_id)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
