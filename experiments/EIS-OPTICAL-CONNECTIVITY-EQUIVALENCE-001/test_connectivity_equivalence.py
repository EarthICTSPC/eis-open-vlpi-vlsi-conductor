"""Validate KLayout evidence for hierarchical GDS component-port binding."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BUILD=ROOT/"build"
r=json.loads((BUILD/"connectivity_equivalence.json").read_text())
g=BUILD/"eis_decomposed_mzi_connectivity.gds"
ports=ROOT/"component_port_manifest.json"
assert r["gds"]["sha256"]==hashlib.sha256(g.read_bytes()).hexdigest()
assert r["component_port_manifest"]["sha256"]==hashlib.sha256(ports.read_bytes()).hexdigest()
assert r["status"]=="OPTICAL_GEOMETRIC_CONNECTIVITY_AND_GDS_COMPONENT_PORT_BINDING_PASS"
b=r["gds_component_binding"]
assert b["passed"] and b["instance_count"]==6 and b["expected_instance_count"]==6
assert b["physical_port_label_count"]==16 and b["physical_port_marker_count"]==16
assert b["component_bounds_checked"]==5
assert not b["missing_cells"] and not b["duplicate_cells"] and not b["unexpected_cells"]
assert not b["instance_errors"] and not b["port_errors"]
assert all(x["port_label_names_match"] for x in b["instances"])
assert all(x["transformed_bounds_match"] is not False for x in b["instances"])
assert r["edge_endpoint_label_count"]==16 and r["expected_edge_endpoint_count"]==16
assert not r["missing_edge_labels"] and not r["duplicate_edge_labels"] and not r["unexpected_edge_labels"]
assert r["edge_count_expected"]==8 and len(r["edge_results"])==8
assert all(x["continuous"] for x in r["edge_results"])
assert all(x["corridor_geometry_fully_covered"] and x["uncovered_corridor_area_dbu2"]==0 for x in r["edge_results"])
assert all(r["checks"].values())
assert "geometry-to-declaration binding only" in r["claim_boundary"].lower()
print("HIERARCHICAL_GDS_COMPONENT_PORT_BINDING_REPORT_PASS")
