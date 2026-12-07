#!/usr/bin/env python3
"""Inspect Tidy3D and ModeSolver APIs; never create or submit a cloud task."""
from __future__ import annotations

import importlib.metadata as metadata
import inspect
import json
import platform
import sys
from pathlib import Path

import tidy3d as td
from tidy3d.plugins.mode import ModeSolver

required = ["Simulation", "Structure", "Box", "GridSpec", "BoundarySpec", "PML", "ModeSpec"]
api = {name: hasattr(td, name) for name in required}
result = {
    "classification": "SOFTWARE_API_PROBE_ONLY",
    "python": sys.version,
    "platform": platform.platform(),
    "tidy3d_version": metadata.version("tidy3d"),
    "tidy3d_module": getattr(td, "__file__", None),
    "mode_solver_imported": True,
    "mode_solver_solve_available": callable(getattr(ModeSolver, "solve", None)),
    "mode_solver_signature": str(inspect.signature(ModeSolver)),
    "required_api": api,
    "all_required_api_present": all(api.values()),
    "cloud_runner_called": False,
    "cloud_task_created": False,
    "simulation_submitted": False,
    "flexcompute_credits_spent": 0,
}
Path("artifacts").mkdir(exist_ok=True)
Path("artifacts/tidy3d_api_probe.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2))
if not result["mode_solver_solve_available"] or not result["all_required_api_present"]:
    raise SystemExit("Tidy3D API probe failed: required ModeSolver API is unavailable.")
