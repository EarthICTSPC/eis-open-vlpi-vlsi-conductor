#!/usr/bin/env python3
"""Headless KLayout hierarchy/OASIS benchmark; no GUI and no foundry PDK."""

from __future__ import annotations

import argparse
import csv
import json
import platform
import resource
import sys
import time
from pathlib import Path

import klayout.db as kdb


def peak_rss_bytes() -> int:
    # Linux reports ru_maxrss in KiB; macOS reports bytes.
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def build_layout(instance_count: int, output_path: Path) -> dict:
    layout = kdb.Layout()
    layout.dbu = 0.001
    ru = layout.create_cell("SYNTHETIC_RU")
    top = layout.create_cell("TOP")

    layer_core = layout.layer(1, 0)
    layer_heater = layout.layer(2, 0)
    layer_metal = layout.layer(3, 0)

    # Generic rectangles only; these are not process design rules.
    ru.shapes(layer_core).insert(kdb.Box(0, 0, 10_000, 500))
    ru.shapes(layer_core).insert(kdb.Box(0, 1_000, 10_000, 1_500))
    ru.shapes(layer_heater).insert(kdb.Box(2_000, 2_000, 8_000, 2_300))
    ru.shapes(layer_metal).insert(kdb.Box(1_000, 3_000, 9_000, 3_400))

    columns = max(1, int(instance_count**0.5))
    pitch_x = 20_000
    pitch_y = 10_000
    generation_start = time.perf_counter()
    for index in range(instance_count):
        x = (index % columns) * pitch_x
        y = (index // columns) * pitch_y
        top.insert(kdb.CellInstArray(ru.cell_index(), kdb.Trans(x, y)))
    generation_seconds = time.perf_counter() - generation_start

    export_start = time.perf_counter()
    layout.write(str(output_path))
    export_seconds = time.perf_counter() - export_start

    reload_start = time.perf_counter()
    reloaded = kdb.Layout()
    reloaded.read(str(output_path))
    reload_seconds = time.perf_counter() - reload_start

    reloaded_top = reloaded.cell("TOP")
    reloaded_ru = reloaded.cell("SYNTHETIC_RU")
    if reloaded_top is None or reloaded_ru is None:
        raise RuntimeError("OASIS reload did not preserve expected cells")

    actual_instances = sum(1 for _ in reloaded_top.each_inst())
    actual_shapes = sum(
        1
        for cell in reloaded.each_cell()
        for layer_index in reloaded.layer_indices()
        for _ in cell.shapes(layer_index).each()
    )
    if actual_instances != instance_count:
        raise RuntimeError(
            f"Instance count mismatch: expected {instance_count}, got {actual_instances}"
        )
    if actual_shapes != 4:
        raise RuntimeError(f"RU shape count mismatch: expected 4, got {actual_shapes}")

    return {
        "requested_ru_instances": instance_count,
        "top_level_instances_after_reload": actual_instances,
        "cell_count_after_reload": reloaded.cells(),
        "ru_shape_count_after_reload": actual_shapes,
        "generation_seconds": round(generation_seconds, 6),
        "oasis_export_seconds": round(export_seconds, 6),
        "oasis_reload_seconds": round(reload_seconds, 6),
        "oasis_bytes": output_path.stat().st_size,
        "peak_rss_bytes_process_high_water": peak_rss_bytes(),
        "oasis_path": str(output_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--sizes", type=int, nargs="+", default=[1, 10, 100, 1000])
    args = parser.parse_args()

    if any(size < 1 for size in args.sizes):
        parser.error("all sizes must be positive integers")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for size in args.sizes:
        rows.append(build_layout(size, args.output_dir / f"synthetic_ru_{size}.oas"))

    manifest = {
        "experiment": "EIS-PHOTONFORGE-HEADLESS-CI-001",
        "classification": "SYNTHETIC_SOFTWARE_INTEGRATION_FIXTURE",
        "foundry_qualification": False,
        "drc_performed": False,
        "lvs_performed": False,
        "simulation_submitted": False,
        "gui_used": False,
        "python": sys.version,
        "platform": platform.platform(),
        "klayout_python_version": getattr(kdb, "__version__", "not-exposed"),
        "rows": rows,
    }

    (args.output_dir / "layout_sweep.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    with (args.output_dir / "layout_sweep.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
