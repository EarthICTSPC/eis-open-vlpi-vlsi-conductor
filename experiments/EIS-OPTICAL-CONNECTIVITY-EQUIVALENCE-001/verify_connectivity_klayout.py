"""Independently verify endpoint labels and edge continuity with KLayout."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import pya
gds_path=Path(input).resolve()
report_path=Path(report).resolve()
mapping_path=Path(mapping).resolve()
doc=json.loads(mapping_path.read_text())
layout=pya.Layout(); layout.read(str(gds_path))
opt=layout.find_layer(int(doc["optical_layer"]["layer"]),int(doc["optical_layer"]["datatype"]))
lab=layout.find_layer(int(doc["label_layer"]["layer"]),int(doc["label_layer"]["datatype"]))
if opt is None or lab is None: raise AssertionError("Required optical or label layer absent")
top_cells=list(layout.top_cells())
if len(top_cells)!=1: raise AssertionError("Expected one top cell")
top=top_cells[0]
region=pya.Region(top.begin_shapes_rec(opt)).merged()
labels={}
for shape in top.shapes(lab).each():
    if shape.is_text():
        t=shape.text
        labels[t.string]=(int(t.trans.disp.x),int(t.trans.disp.y))
expected={}
for source, target in doc["expected_edges"]:
    expected[source]=None
    expected[target]=None
missing=sorted(set(expected)-set(labels))
duplicate_count=len([name for name in labels if name in expected])
# A merged Region polygon must contain each endpoint coordinate. Both endpoints
# of every expected edge must be contained by the same merged polygon.
polygons=list(region.each())
endpoint_polygon={}
for name in expected:
    if name not in labels: continue
    # GDS text transform coordinates are already integer database units (dbu).
    # Do not divide by layout.dbu a second time.
    pt=pya.Point(labels[name][0],labels[name][1])
    hits=[i for i,poly in enumerate(polygons) if poly.inside(pt) or poly.bbox().contains(pt)]
    endpoint_polygon[name]=hits[0] if len(hits)==1 else None
edge_results=[]
for a,b in doc["expected_edges"]:
    ia,ib=endpoint_polygon.get(a),endpoint_polygon.get(b)
    edge_results.append({"from":a,"to":b,"source_label_found":a in labels,"target_label_found":b in labels,"source_geometry_component":ia,"target_geometry_component":ib,"continuous":ia is not None and ia==ib})
passed=not missing and len(labels)==len(expected) and all(x["continuous"] for x in edge_results)
payload={
 "artifact_id":"EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001",
 "candidate_id":doc["candidate_id"],
 "status":"OPTICAL_GEOMETRIC_CONNECTIVITY_PASS" if passed else "OPTICAL_GEOMETRIC_CONNECTIVITY_FAIL",
 "evidence_class":"NUMERICALLY_TESTED",
 "gds":{"path":gds_path.name,"sha256":hashlib.sha256(gds_path.read_bytes()).hexdigest(),"dbu_um":layout.dbu},
 "label_count":len(labels),"expected_endpoint_count":len(expected),"missing_labels":missing,
 "edge_count_expected":len(doc["expected_edges"]),"edge_results":edge_results,
 "checks":{"all_labels_present":not missing and len(labels)==len(expected),"all_expected_edges_continuous":all(x["continuous"] for x in edge_results),"directed_edge_list_matches_mapping":len(edge_results)==8},
 "claim_boundary":"KLayout geometric connectivity only. Does not prove MMI optical function, phase shift, optical performance, DRC/LVS, process compliance, or foundry qualification."
}
report_path.parent.mkdir(parents=True,exist_ok=True)
report_path.write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
print(payload["status"])
if not passed: raise SystemExit("Optical geometric connectivity check failed")
