# EIS-PHOTONFORGE-NATIVE-ASYNC-MCP-001

**Status:** experimental; first CI attempt exposed a dependency conflict; isolated environments are now used for the rerun.

## Purpose

Test whether PhotonForge 2.2 can act as a headless physical-construction backend for a requirements-driven EIS flow, and independently test the current asynchronous MCP Python SDK.

This experiment extends the isolated headless baseline without changing existing EIS contracts or the previous experiment branch.

## Experiment A — PhotonForge-native construction

- Define a small synthetic RU-like component with PhotonForge's documented `@parametric_component` API.
- Generate two parameter variants from explicit arguments.
- Export both components directly through PhotonForge's `write_layout` API to OASIS.
- Re-open the OASIS outputs independently with KLayout and compare geometry bounds.
- Record package versions, timing, file sizes, component metadata, and validation results.

The fixture is deliberately generic geometry on the basic demonstration technology. It is not Tian geometry, not the EIS SOI stack, not a foundry PDK, and not a fabrication candidate.

## Experiment B — asynchronous MCP

Use a separate virtual environment with the official MCP Python SDK v2, pinned to `mcp==2.3.0`. Register an `async def` tool, call it concurrently twice through the SDK Client, and assert that the server observed overlapping handler execution.

This verifies SDK async behavior only. It does not connect to FlexCompute, invoke a remote tool, require an API key, or submit a simulation.

## Dependency isolation finding

The first CI attempt found a real resolver conflict: PhotonForge 2.2 depends on Tidy3D 2.12, which requires `fastmcp>=3.4.4,<4`. The separately latest FastMCP 4.2.7 cannot be installed into that same environment. Therefore:
- PhotonForge/Tidy3D and its compatible FastMCP 3.x dependency stay in the physical-design environment.
- Official MCP SDK 2.3.0 is installed and tested in a separate venv.
- FastMCP 4.2.7 is recorded as the current standalone release but is not installed into the PhotonForge environment.
- FlexCompute `tidy3d-mcp 0.16.12` is recorded as a distinct runtime package; its remote service is not contacted.

The official SDK v2 is async-capable; the acceptance test checks actual overlapping async handler execution rather than relying on a version string alone.

## Explicit non-goals

- No GUI, LiveViewer, browser automation, or interactive design surface.
- No paid Tidy3D/FlexCompute simulation or FlexCredit consumption.
- No remote MCP connection, credentials, or side-effecting tool call.
- No foundry PDK or proprietary rule deck.
- No claim of DRC/LVS verification or foundry qualification.
- No claim of VLPI-scale capacity or correct-by-construction RU semantics.
- No architecture search or CRC reduction delegated to PhotonForge.

## Acceptance

1. PhotonForge-native parametric function constructs both parameter variants.
2. PhotonForge exports both variants to non-empty OASIS files.
3. KLayout independently reloads both files and confirms that the geometry differs in the expected parameter dimension.
4. MCP SDK v2 async tool is callable, and two concurrent calls overlap at the handler.
5. JSON/CSV evidence and OASIS outputs are retained as workflow artifacts.
6. Environment manifest records the actual resolved versions in each isolated environment.

A successful run establishes a headless native-construction proof of concept and an isolated async MCP SDK test. It does not establish that PhotonForge is already a complete VLPI physical backend.

## Reproduction

```bash
python -m pip install "photonforge>=2.2,<2.3" "klayout>=0.29.12"
python experiments/EIS-PHOTONFORGE-NATIVE-ASYNC-MCP-001/build_native_ru.py --output-dir artifacts

python -m venv .venv-mcp2
.venv-mcp2/bin/python -m pip install "mcp==2.3.0"
.venv-mcp2/bin/python experiments/EIS-PHOTONFORGE-NATIVE-ASYNC-MCP-001/test_async_mcp.py
```

The FlexCompute `tidy3d-mcp` runtime is recorded as a distinct package; remote execution is deliberately excluded.
