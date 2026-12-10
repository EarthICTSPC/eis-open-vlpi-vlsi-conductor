"""Independent GDS inspection using KLayout's own batch Python API.

Run inside KLayout:
  klayout -b -r inspect_gds_klayout.py -rd input=build/eis_generic_mzi_candidate.gds -rd report=build/klayout_inspection.json
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pya


gds_path = Path(input).resolve()
report_path = Path(report).resolve()
if not gds_path.is_file():
    raise FileNotFoundError(gds_path)

layout = pya.Layout()
layout.read(str(gds_path))

top_cells = list(layout.top_cells())
if not top_cells:
    raise AssertionError("KLayout found no top-level cells")

top = top_cells[0]
bbox = top.bbox()
if bbox.empty() or bbox.width() <= 0 or bbox.height() <= 0:
    raise AssertionError("KLayout found empty top-cell geometry")

layer_inventory = []
total_shapes = 0
for layer_index in layout.layer_indexes():
    info = layout.get_info(layer_index)
    layer_shapes = 0
    for cell in layout.each_cell():
        layer_shapes += cell.shapes(layer_index).size()
    total_shapes += layer_shapes
    layer_inventory.append(
        {
            "layer": int(info.layer),
            "datatype": int(info.datatype),
            "shape_count": int(layer_shapes),
        }
    )

if total_shapes <= 0 or not layer_inventory:
    raise AssertionError("KLayout found no physical shapes or layers")

dbu = float(layout.dbu)
payload = {
    "inspection_id": "EIS-LOGICAL-TO-PHYSICAL-001-KLAYOUT-INSPECTION",
    "status": "KLAYOUT_INDEPENDENT_GDS_PARSE_PASSED",
    "inspector": "KLayout batch database API",
    "gds": {
        "path": gds_path.name,
        "size_bytes": gds_path.stat().st_size,
        "sha256": hashlib.sha256(gds_path.read_bytes()).hexdigest(),
    },
    "database": {
        "dbu_um": dbu,
        "cell_count": len(list(layout.each_cell())),
        "top_cell_names": [cell.name for cell in top_cells],
        "top_cell_bbox_um": {
            "width": float(bbox.width() * dbu),
            "height": float(bbox.height() * dbu),
            "left": float(bbox.left * dbu),
            "bottom": float(bbox.bottom * dbu),
            "right": float(bbox.right * dbu),
            "top": float(bbox.top * dbu),
        },
        "layer_count": len(layer_inventory),
        "total_shapes_across_cells": int(total_shapes),
        "layers": layer_inventory,
    },
    "checks": {
        "independent_gds_parser": True,
        "top_cell_present": True,
        "nonempty_geometry": True,
        "layer_inventory_present": True,
        "port_connectivity_equivalence": "NOT_CHECKED",
        "minimum_bend_radius": "NOT_CHECKED",
        "minimum_waveguide_spacing": "NOT_CHECKED",
        "foundry_drc_lvs": "NOT_RUN",
        "optical_performance": "NOT_SIMULATED",
    },
    "claim_boundary": (
        "Independent GDS database parse and structural inventory only; "
        "not connectivity equivalence, DRC/LVS, optical validation, "
        "Tian reproduction, or foundry qualification."
    ),
}
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
print("KLAYOUT_INDEPENDENT_INSPECTION_PASS")
print(f"KLAYOUT_REPORT: {report_path}")
