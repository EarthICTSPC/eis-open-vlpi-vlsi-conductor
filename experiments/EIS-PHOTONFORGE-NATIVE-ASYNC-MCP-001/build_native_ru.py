#!/usr/bin/env python3
"""Headless PhotonForge-native parametric component export and KLayout check."""

from __future__ import annotations

import argparse
import csv
import importlib.metadata as metadata
import json
import platform
import sys
import time
from pathlib import Path

import klayout.db as kdb
import photonforge as pf


pf.config.default_technology = pf.basic_technology()


@pf.parametric_component
def synthetic_ru(*, length: float = 100.0, width: float = 2.0):
    """Generic synthetic RU-like metal geometry; not a process PCell."""
    component = pf.Component()
    component.add("METAL", pf.Rectangle(center=(0, 0), size=(length, width)))
    return component


def distribution_version(name: str) -> str:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return "not-installed"


def inspect_oasis(path: Path) -> dict:
    layout = kdb.Layout()
    layout.read(str(path))
    top = layout.top_cell()
    if top is None:
        raise RuntimeError(f"No top cell found after KLayout reload: {path}")
    bbox = top.dbbox()
    shapes = sum(
        1
        for cell in layout.each_cell()
        for layer_index in layout.layer_indices()
        for _ in cell.shapes(layer_index).each()
    )
    return {
        "top_cell": top.name,
        "cell_count": layout.cells(),
        "shape_count": shapes,
        "bbox_width": float(bbox.width()),
        "bbox_height": float(bbox.height()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    variants = [(100.0, 2.0), (100.0, 4.0)]
    rows = []
    for length, width in variants:
        name = f"synthetic_ru_width_{int(width)}"
        start = time.perf_counter()
        component = synthetic_ru(length=length, width=width)
        build_seconds = time.perf_counter() - start

        output = args.output_dir / f"{name}.oas"
        export_start = time.perf_counter()
        pf.write_layout(str(output), component)
        export_seconds = time.perf_counter() - export_start
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError(f"PhotonForge produced an empty OASIS file: {output}")

        inspect_start = time.perf_counter()
        independent = inspect_oasis(output)
        inspect_seconds = time.perf_counter() - inspect_start
        if independent["shape_count"] < 1:
            raise RuntimeError(f"No geometry survived OASIS reload: {output}")

        rows.append({
            "component_name": component.name,
            "length_parameter": length,
            "width_parameter": width,
            "build_seconds": round(build_seconds, 6),
            "photonforge_export_seconds": round(export_seconds, 6),
            "klayout_reload_inspect_seconds": round(inspect_seconds, 6),
            "oasis_bytes": output.stat().st_size,
            "oasis_path": str(output),
            **independent,
        })

    # The changed width must be observable in the independent geometry readback.
    if rows[0]["bbox_height"] == rows[1]["bbox_height"]:
        raise RuntimeError("KLayout readback did not detect the parameterized width change")

    manifest = {
        "experiment": "EIS-PHOTONFORGE-NATIVE-ASYNC-MCP-001",
        "classification": "SYNTHETIC_SOFTWARE_INTEGRATION_FIXTURE",
        "technology": "PhotonForge basic demonstration technology",
        "photonforge_version": distribution_version("photonforge"),
        "klayout_version": distribution_version("klayout"),
        "python": sys.version,
        "platform": platform.platform(),
        "gui_used": False,
        "liveviewer_used": False,
        "simulation_submitted": False,
        "foundry_qualification": False,
        "rows": rows,
    }
    (args.output_dir / "native_build_results.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    with (args.output_dir / "native_build_results.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
