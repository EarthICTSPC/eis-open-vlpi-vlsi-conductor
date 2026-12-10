"""Independently verify mapped corridors and component-port semantics in GDS."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import pya

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from component_port_semantics import validate_files

gds_path=Path(input).resolve()
report_path=Path(report).resolve()
mapping_path=Path(mapping).resolve()
ports_path=Path(ports).resolve()
doc=json.loads(mapping_path.read_text())
port_errors=validate_files(mapping_path,ports_path)
layout=pya.Layout()
layout.read(str(gds_path))
opt=layout.find_layer(int(doc["optical_layer"]["layer"]),int(doc["optical_layer"]["datatype"]))
lab=layout.find_layer(int(doc["label_layer"]["layer"]),int(doc["label_layer"]["datatype"]))
if opt is None or lab is None:
    raise AssertionError("Required optical or label layer absent")
top_cells=list(layout.top_cells())
if len(top_cells)!=1:
    raise AssertionError("Expected one top cell")
top=top_cells[0]
optical_region=pya.Region(top.begin_shapes_rec(opt)).merged()

# Preserve all text instances so duplicate endpoint labels cannot be hidden.
label_instances={}
for shape in top.shapes(lab).each():
    if shape.is_text():
        text_shape=shape.text
        label_instances.setdefault(text_shape.string,[]).append(
            (int(text_shape.trans.disp.x),int(text_shape.trans.disp.y))
        )

edges=doc["expected_edges"]
expected_names=[]
for edge in edges:
    expected_names.extend([edge["from"],edge["to"]])
missing=sorted(set(expected_names)-set(label_instances))
duplicates=sorted(name for name,coords in label_instances.items() if len(coords)!=1)
unexpected=sorted(set(label_instances)-set(expected_names))
dbu=layout.dbu

def dbu_point(point_um):
    return pya.Point(round(float(point_um[0])/dbu),round(float(point_um[1])/dbu))

def corridor_polygon(edge):
    (x1,y1),(x2,y2)=edge["start_um"],edge["end_um"]
    half=float(edge["width_um"])/2
    if abs(float(y2)-float(y1)) < 1e-12:
        pts=[(x1,y1-half),(x2,y2-half),(x2,y2+half),(x1,y1+half)]
    elif abs(float(x2)-float(x1)) < 1e-12:
        pts=[(x1-half,y1),(x2-half,y2),(x2+half,y2),(x1+half,y1)]
    else:
        raise AssertionError("Only axis-aligned corridors are supported")
    return pya.Polygon([dbu_point(p) for p in pts])

edge_results=[]
for edge in edges:
    source,target=edge["from"],edge["to"]
    expected_source=dbu_point(edge["start_um"])
    expected_target=dbu_point(edge["end_um"])
    source_coords=label_instances.get(source,[])
    target_coords=label_instances.get(target,[])
    source_match=len(source_coords)==1 and source_coords[0]==(expected_source.x,expected_source.y)
    target_match=len(target_coords)==1 and target_coords[0]==(expected_target.x,expected_target.y)
    corridor=pya.Region(corridor_polygon(edge))
    uncovered=corridor-optical_region
    corridor_covered=uncovered.is_empty()
    edge_results.append({
        "from":source,"to":target,
        "source_label_found":len(source_coords)==1,
        "target_label_found":len(target_coords)==1,
        "source_label_coordinate_matches":source_match,
        "target_label_coordinate_matches":target_match,
        "corridor_geometry_fully_covered":corridor_covered,
        "uncovered_corridor_area_dbu2":int(uncovered.area()),
        "continuous":source_match and target_match and corridor_covered
    })

all_labels=(not missing and not duplicates and not unexpected and len(expected_names)==len(set(expected_names)))
all_edges=all(x["continuous"] for x in edge_results)
port_semantics_pass=(len(port_errors)==0)
passed=all_labels and len(edge_results)==8 and all_edges and port_semantics_pass
payload={
 "artifact_id":"EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001",
 "candidate_id":doc["candidate_id"],
 "status":"OPTICAL_GEOMETRIC_CONNECTIVITY_AND_PORT_SEMANTICS_PASS" if passed else "OPTICAL_GEOMETRIC_CONNECTIVITY_OR_PORT_SEMANTICS_FAIL",
 "evidence_class":"NUMERICALLY_TESTED",
 "gds":{"path":gds_path.name,"sha256":hashlib.sha256(gds_path.read_bytes()).hexdigest(),"dbu_um":dbu},
 "component_port_manifest":{"path":ports_path.name,"sha256":hashlib.sha256(ports_path.read_bytes()).hexdigest()},
 "component_port_semantics":{"passed":port_semantics_pass,"error_count":len(port_errors),"errors":port_errors},
 "label_count":sum(len(v) for v in label_instances.values()),
 "expected_endpoint_count":len(set(expected_names)),
 "missing_labels":missing,
 "duplicate_labels":duplicates,
 "unexpected_labels":unexpected,
 "edge_count_expected":len(edges),
 "edge_results":edge_results,
 "checks":{
  "all_labels_present_and_unique":all_labels,
  "all_edge_corridors_fully_covered":all_edges,
  "all_endpoints_match_named_component_ports":port_semantics_pass,
  "directed_edge_list_matches_mapping":len(edge_results)==8
 },
 "claim_boundary":"KLayout checks mapped corridor geometry and endpoint labels. A separate manifest validator checks named component-port identity, exact port centers, component-boundary membership where declared, and source/target outward orientation against directed edge travel. Component bodies remain geometric placeholders: this does not prove internal optical device behavior, MMI function, phase shift, optical performance, DRC/LVS, process compliance, or foundry qualification."
}
report_path.parent.mkdir(parents=True,exist_ok=True)
report_path.write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
print(payload["status"])
if not passed:
    raise SystemExit("Optical connectivity or component-port semantics check failed")
