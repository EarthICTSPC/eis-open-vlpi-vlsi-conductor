"""Validate corridor and component-port semantics evidence and claim limits."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BUILD=ROOT/"build"
r=json.loads((BUILD/"connectivity_equivalence.json").read_text())
g=BUILD/"eis_decomposed_mzi_connectivity.gds"
ports=ROOT/"component_port_manifest.json"
assert r["gds"]["sha256"]==hashlib.sha256(g.read_bytes()).hexdigest()
assert r["component_port_manifest"]["sha256"]==hashlib.sha256(ports.read_bytes()).hexdigest()
assert r["status"]=="OPTICAL_GEOMETRIC_CONNECTIVITY_AND_PORT_SEMANTICS_PASS"
assert r["component_port_semantics"]["passed"] and r["component_port_semantics"]["error_count"]==0
assert r["label_count"]==16 and r["expected_endpoint_count"]==16
assert not r["missing_labels"] and not r["duplicate_labels"] and not r["unexpected_labels"]
assert r["edge_count_expected"]==8 and len(r["edge_results"])==8
assert all(e["continuous"] for e in r["edge_results"])
assert all(e["source_label_coordinate_matches"] and e["target_label_coordinate_matches"] for e in r["edge_results"])
assert all(e["corridor_geometry_fully_covered"] and e["uncovered_corridor_area_dbu2"]==0 for e in r["edge_results"])
assert all(r["checks"].values())
assert "component bodies remain geometric placeholders" in r["claim_boundary"].lower()
print("OPTICAL_CONNECTIVITY_AND_COMPONENT_PORT_REPORT_TESTS_PASS")
