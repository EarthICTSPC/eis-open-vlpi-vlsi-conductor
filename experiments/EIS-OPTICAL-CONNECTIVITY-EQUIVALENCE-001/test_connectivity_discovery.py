"""Validate the discovery report without mistaking it for equivalence."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"

def main() -> None:
    report = json.loads((BUILD / "connectivity_discovery.json").read_text())
    gds = BUILD / "eis_generic_mzi_candidate.gds"
    assert report["artifact_id"] == "EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001"
    assert report["gds"]["sha256"] == hashlib.sha256(gds.read_bytes()).hexdigest()
    assert report["database"]["cell_count"] >= 1
    assert report["checks"]["independent_klayout_parse"] is True
    assert report["checks"]["cell_and_instance_inventory"] is True
    assert report["checks"]["shape_inventory"] is True
    assert report["checks"]["text_labels_extracted"] is True
    assert report["logical_requirement"]["expected_directed_edge_count"] == 8
    assert report["checks"]["all_logical_endpoints_mapped"] is False
    assert report["checks"]["physical_continuity_checked"] is False
    assert report["checks"]["eight_edge_graph_equivalence"] is False
    assert report["status"] in {
        "BLOCKED_INSUFFICIENT_PHYSICAL_ENDPOINT_IDENTITY",
        "DISCOVERY_ONLY_ENDPOINT_LABELS_PRESENT_MAPPING_REQUIRED",
    }
    print("CONNECTIVITY_DISCOVERY_REPORT_TESTS_PASS")

if __name__ == "__main__":
    main()
