"""Validate the KLayout connectivity-equivalence report and its claim limits."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BUILD=ROOT/"build"
r=json.loads((BUILD/"connectivity_equivalence.json").read_text())
g=BUILD/"eis_decomposed_mzi_connectivity.gds"
assert r["gds"]["sha256"]==hashlib.sha256(g.read_bytes()).hexdigest()
assert r["status"]=="OPTICAL_GEOMETRIC_CONNECTIVITY_PASS"
assert r["label_count"]==16 and r["expected_endpoint_count"]==16
assert r["edge_count_expected"]==8 and len(r["edge_results"])==8
assert all(e["continuous"] for e in r["edge_results"])
assert r["checks"]["all_labels_present"] and r["checks"]["all_expected_edges_continuous"]
assert "Does not prove MMI optical function" in r["claim_boundary"]
print("OPTICAL_GEOMETRIC_CONNECTIVITY_REPORT_TESTS_PASS")
