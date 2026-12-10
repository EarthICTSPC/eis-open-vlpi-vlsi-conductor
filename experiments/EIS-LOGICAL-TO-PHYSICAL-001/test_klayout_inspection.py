"""Acceptance checks for the independent KLayout GDS inspection report."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"


def main() -> None:
    manifest = json.loads((BUILD / "candidate_manifest.json").read_text())
    report = json.loads((BUILD / "klayout_inspection.json").read_text())
    gds = BUILD / manifest["gds"]["path"]

    assert report["status"] == "KLAYOUT_INDEPENDENT_GDS_PARSE_PASSED"
    assert report["inspector"] == "KLayout batch database API"
    assert report["gds"]["sha256"] == hashlib.sha256(gds.read_bytes()).hexdigest()
    assert report["gds"]["sha256"] == manifest["gds"]["sha256"]
    assert report["database"]["cell_count"] >= 1
    assert report["database"]["layer_count"] >= 1
    assert report["database"]["total_shapes_across_cells"] > 0
    assert report["database"]["top_cell_bbox_um"]["width"] > 0
    assert report["database"]["top_cell_bbox_um"]["height"] > 0
    assert report["checks"]["independent_gds_parser"] is True
    assert report["checks"]["port_connectivity_equivalence"] == "NOT_CHECKED"
    assert report["checks"]["minimum_bend_radius"] == "NOT_CHECKED"
    assert report["checks"]["minimum_waveguide_spacing"] == "NOT_CHECKED"
    print("KLAYOUT_INSPECTION_TESTS_PASS")


if __name__ == "__main__":
    main()
