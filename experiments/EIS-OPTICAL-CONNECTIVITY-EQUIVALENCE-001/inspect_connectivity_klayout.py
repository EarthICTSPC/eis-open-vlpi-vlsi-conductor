"""KLayout discovery report for the optical-connectivity equivalence gate.

This script intentionally diagnoses missing endpoint identity; it does not infer
logical connectivity from a nonempty GDS or from a top-level port count.
Run with:
  klayout -b -r inspect_connectivity_klayout.py -rd input=...gds -rd report=...json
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
if len(top_cells) != 1:
    raise AssertionError(f"Expected exactly one top cell; found {len(top_cells)}")

cells = []
text_labels = []
for cell in layout.each_cell():
    cell_record = {
        "name": cell.name,
        "instances": [],
        "shapes_by_layer": [],
    }
    for inst in cell.each_inst():
        cell_record["instances"].append({
            "cell_name": inst.cell.name,
            "transformation": str(inst.trans),
        })
    for layer_index in layout.layer_indexes():
        shape_count = 0
        for shape in cell.shapes(layer_index).each():
            shape_count += 1
            if shape.is_text():
                label = shape.text
                text_labels.append({
                    "cell": cell.name,
                    "layer": {
                        "layer": int(layout.get_info(layer_index).layer),
                        "datatype": int(layout.get_info(layer_index).datatype),
                    },
                    "text": label.string,
                    "x_dbu": int(label.trans.disp.x),
                    "y_dbu": int(label.trans.disp.y),
                })
        if shape_count:
            info = layout.get_info(layer_index)
            cell_record["shapes_by_layer"].append({
                "layer": int(info.layer),
                "datatype": int(info.datatype),
                "shape_count": shape_count,
            })
    cells.append(cell_record)

logical_endpoint_count = 16
status = (
    "BLOCKED_INSUFFICIENT_PHYSICAL_ENDPOINT_IDENTITY"
    if not text_labels
    else "DISCOVERY_ONLY_ENDPOINT_LABELS_PRESENT_MAPPING_REQUIRED"
)
payload = {
    "artifact_id": "EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001",
    "candidate_id": "EIS-GENERIC-MZI-CANDIDATE-001",
    "status": status,
    "evidence_class": "NUMERICALLY_TESTED",
    "gds": {
        "path": gds_path.name,
        "size_bytes": gds_path.stat().st_size,
        "sha256": hashlib.sha256(gds_path.read_bytes()).hexdigest(),
    },
    "database": {
        "dbu_um": float(layout.dbu),
        "top_cell_names": [cell.name for cell in top_cells],
        "cell_count": len(cells),
        "cells": cells,
        "text_label_count": len(text_labels),
        "text_labels": text_labels,
    },
    "logical_requirement": {
        "expected_directed_edge_count": 8,
        "required_endpoint_count": logical_endpoint_count,
    },
    "checks": {
        "independent_klayout_parse": True,
        "cell_and_instance_inventory": True,
        "shape_inventory": True,
        "text_labels_extracted": True,
        "all_logical_endpoints_mapped": False,
        "physical_continuity_checked": False,
        "eight_edge_graph_equivalence": False,
    },
    "claim_boundary": (
        "GDS structure and text-label discovery only. No optical connectivity "
        "equivalence is established. Text labels, if present, are not by "
        "themselves proof of endpoint attachment or graph equivalence."
    ),
}
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
print(f"CONNECTIVITY_DISCOVERY_STATUS: {status}")
print(f"CONNECTIVITY_DISCOVERY_REPORT: {report_path}")
