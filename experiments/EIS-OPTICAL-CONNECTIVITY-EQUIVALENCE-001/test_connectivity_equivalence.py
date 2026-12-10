"""Validate per-edge corridor evidence and its claim limits."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BUILD=ROOT/"build"
r=json.loads((BUILD/"connectivity_equivalence.json").read_text())
g=BUILD/"eis_decomposed_mzi_connectivity.gds"
assert r["gds"]["sha256"]==hashlib.sha256(g.read_bytes()).hexdigest()
assert r["status"]=="OPTICAL_GEOMETRIC_CONNECTIVITY_PASS"
assert r["label_count"]==16 and r["expected_endpoint_count"]==16
assert not r["missing_labels"] and not r["duplicate_labels"] and not r["unexpected_labels"]
assert r["edge_count_expected"]==8 and len(r["edge_results"])==8
assert all(e["continuous"] for e in r["edge_results"])
assert all(e["source_label_coordinate_matches"] and e["target_label_coordinate_matches"] for e in r["edge_results"])
assert all(e["corridor_geometry_fully_covered"] and e["uncovered_corridor_area_dbu2"]==0 for e in r["edge_results"])
assert r["checks"]["all_labels_present_and_unique"] and r["checks"]["all_edge_corridors_fully_covered"]
assert "component-internal port semantics" in r["claim_boundary"]
print("OPTICAL_EDGE_CORRIDOR_REPORT_TESTS_PASS")
