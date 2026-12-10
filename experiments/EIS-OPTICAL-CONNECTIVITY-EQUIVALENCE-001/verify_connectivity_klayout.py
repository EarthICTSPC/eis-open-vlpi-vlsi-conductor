"""Independently verify hierarchical GDS component and port bindings with KLayout."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
import pya

gds_path=Path(input).resolve()
report_path=Path(report).resolve()
mapping_path=Path(mapping).resolve()
ports_path=Path(ports).resolve()
sys.path.insert(0,str(mapping_path.parent))
from component_port_semantics import validate_files

doc=json.loads(mapping_path.read_text())
port_doc=json.loads(ports_path.read_text())
declaration_errors=validate_files(mapping_path,ports_path)
layout=pya.Layout()
layout.read(str(gds_path))
opt=layout.find_layer(int(doc["optical_layer"]["layer"]),int(doc["optical_layer"]["datatype"]))
edge_lab=layout.find_layer(int(doc["label_layer"]["layer"]),int(doc["label_layer"]["datatype"]))
marker_layer=layout.find_layer(int(port_doc["port_marker_layer"]["layer"]),int(port_doc["port_marker_layer"]["datatype"]))
port_label_layer=layout.find_layer(int(port_doc["port_label_layer"]["layer"]),int(port_doc["port_label_layer"]["datatype"]))
if any(x is None for x in [opt,edge_lab,marker_layer,port_label_layer]):
    raise AssertionError("Required optical, edge-label, port-marker, or port-label layer absent")
top_cells=list(layout.top_cells())
if len(top_cells)!=1:
    raise AssertionError("Expected exactly one top cell")
top=top_cells[0]
dbu=layout.dbu

def dbu_point(point_um):
    return pya.Point(round(float(point_um[0])/dbu),round(float(point_um[1])/dbu))

def orientation_from_vector(dx,dy):
    if dx>0 and dy==0: return 0
    if dx==0 and dy>0: return 90
    if dx<0 and dy==0: return 180
    if dx==0 and dy<0: return 270
    return None

def local_direction(angle):
    return {0:(1,0),90:(0,1),180:(-1,0),270:(0,-1)}[int(angle)%360]

# Index direct GDS child references by the actual referenced cell name.
actual_refs={}
for inst in top.each_inst():
    name=inst.cell.name
    actual_refs.setdefault(name,[]).append(inst)
expected_cells={entry["gds_cell"]:entry for entry in port_doc["instances"]}
missing_cells=sorted(set(expected_cells)-set(actual_refs))
duplicate_cells=sorted(name for name,refs in actual_refs.items() if len(refs)!=1)
unexpected_cells=sorted(set(actual_refs)-set(expected_cells))
instance_errors=[]
port_errors=[]
instance_results=[]
port_count=0
marker_count=0
bounds_checked=0

for cell_name,entry in expected_cells.items():
    refs=actual_refs.get(cell_name,[])
    if len(refs)!=1:
        instance_errors.append("expected exactly one top-level reference to cell "+cell_name)
        continue
    inst=refs[0]
    cell=inst.cell
    trans=inst.trans
    declared_ports={p["name"]:p for p in entry["ports"]}
    actual_port_labels={}
    for shape in cell.shapes(port_label_layer).each():
        if shape.is_text():
            t=shape.text
            label=t.string
            if label.startswith("PORT:"):
                actual_port_labels.setdefault(label[5:],[]).append((int(t.trans.disp.x),int(t.trans.disp.y)))
    missing_ports=sorted(set(declared_ports)-set(actual_port_labels))
    duplicate_ports=sorted(name for name,coords in actual_port_labels.items() if len(coords)!=1)
    unexpected_ports=sorted(set(actual_port_labels)-set(declared_ports))
    if missing_ports: port_errors.append(cell_name+": missing physical port labels "+",".join(missing_ports))
    if duplicate_ports: port_errors.append(cell_name+": duplicate physical port labels "+",".join(duplicate_ports))
    if unexpected_ports: port_errors.append(cell_name+": unexpected physical port labels "+",".join(unexpected_ports))

    marker_shapes=list(cell.shapes(marker_layer).each())
    marker_count+=len(marker_shapes)
    if len(marker_shapes)!=len(declared_ports):
        port_errors.append(cell_name+": physical marker count does not equal declared port count")
    marker_centers=[]
    for shape in marker_shapes:
        b=shape.bbox()
        marker_centers.append(((int(b.left)+int(b.right))//2,(int(b.bottom)+int(b.top))//2))

    for pname,pdecl in declared_ports.items():
        port_count+=1
        local=dbu_point(pdecl["center_um"])
        labels=actual_port_labels.get(pname,[])
        local_label_match=len(labels)==1 and labels[0]==(local.x,local.y)
        if not local_label_match:
            port_errors.append(cell_name+"."+pname+": physical GDS port-label coordinate differs from component-local declaration")
        marker_match=marker_centers.count((local.x,local.y))==1
        if not marker_match:
            port_errors.append(cell_name+"."+pname+": no unique physical marker polygon at declared component-local port center")
        global_point=trans*local
        expected_global=dbu_point(pdecl["center_um"])
        global_center_match=(global_point.x==expected_global.x and global_point.y==expected_global.y)
        if not global_center_match:
            port_errors.append(cell_name+"."+pname+": transformed GDS port center differs from declared global center")
        vx,vy=local_direction(pdecl["orientation_deg"])
        delta=max(1,round(1.0/dbu))
        transformed_tip=trans*pya.Point(local.x+vx*delta,local.y+vy*delta)
        transformed_angle=orientation_from_vector(transformed_tip.x-global_point.x,transformed_tip.y-global_point.y)
        orientation_match=transformed_angle==int(pdecl["orientation_deg"])%360
        if not orientation_match:
            port_errors.append(cell_name+"."+pname+": transformed GDS port orientation differs from declared global orientation")

    bbox_decl=entry.get("bbox_um")
    bounds_match=True
    if bbox_decl is not None:
        region=pya.Region(cell.begin_shapes_rec(opt)).merged()
        if region.is_empty():
            bounds_match=False
        else:
            b=region.bbox()
            corners=[trans*pya.Point(b.left,b.bottom),trans*pya.Point(b.left,b.top),
                     trans*pya.Point(b.right,b.bottom),trans*pya.Point(b.right,b.top)]
            actual=(min(p.x for p in corners),min(p.y for p in corners),
                    max(p.x for p in corners),max(p.y for p in corners))
            expected=tuple(round(float(v)/dbu) for v in bbox_decl)
            bounds_match=actual==expected
        if not bounds_match:
            instance_errors.append(cell_name+": transformed optical geometry bounds differ from manifest")
        else:
            bounds_checked+=1
    instance_results.append({
      "manifest_instance":entry["instance"],"gds_cell":cell_name,
      "reference_count":len(refs),"physical_port_label_count":len(actual_port_labels),
      "physical_marker_count":len(marker_shapes),"declared_port_count":len(declared_ports),
      "transformed_bounds_match":bounds_match if bbox_decl is not None else None,
      "port_label_names_match":not missing_ports and not duplicate_ports and not unexpected_ports
    })

# Existing top-cell endpoint labels and eight geometric corridors are checked independently.
edge_labels={}
for shape in top.shapes(edge_lab).each():
    if shape.is_text():
        t=shape.text
        edge_labels.setdefault(t.string,[]).append((int(t.trans.disp.x),int(t.trans.disp.y)))
edges=doc["expected_edges"]
expected_names=[]
for edge in edges: expected_names.extend([edge["from"],edge["to"]])
missing_labels=sorted(set(expected_names)-set(edge_labels))
duplicate_labels=sorted(name for name,coords in edge_labels.items() if len(coords)!=1)
unexpected_labels=sorted(set(edge_labels)-set(expected_names))
all_edge_labels=(not missing_labels and not duplicate_labels and not unexpected_labels and len(expected_names)==len(set(expected_names)))

def corridor_polygon(edge):
    (x1,y1),(x2,y2)=edge["start_um"],edge["end_um"]
    half=float(edge["width_um"])/2
    if abs(float(y2)-float(y1))<1e-12:
        pts=[(x1,y1-half),(x2,y2-half),(x2,y2+half),(x1,y1+half)]
    elif abs(float(x2)-float(x1))<1e-12:
        pts=[(x1-half,y1),(x2-half,y2),(x2+half,y2),(x1+half,y1)]
    else: raise AssertionError("Only axis-aligned corridors are supported")
    return pya.Polygon([dbu_point(p) for p in pts])

optical_region=pya.Region(top.begin_shapes_rec(opt)).merged()
edge_results=[]
for edge in edges:
    src,dst=edge["from"],edge["to"]
    p1,p2=dbu_point(edge["start_um"]),dbu_point(edge["end_um"])
    src_labels=edge_labels.get(src,[]); dst_labels=edge_labels.get(dst,[])
    src_match=len(src_labels)==1 and src_labels[0]==(p1.x,p1.y)
    dst_match=len(dst_labels)==1 and dst_labels[0]==(p2.x,p2.y)
    uncovered=pya.Region(corridor_polygon(edge))-optical_region
    covered=uncovered.is_empty()
    edge_results.append({"from":src,"to":dst,"source_label_coordinate_matches":src_match,
      "target_label_coordinate_matches":dst_match,"corridor_geometry_fully_covered":covered,
      "uncovered_corridor_area_dbu2":int(uncovered.area()),
      "continuous":src_match and dst_match and covered})

all_edges=all(x["continuous"] for x in edge_results)
instances_pass=not missing_cells and not duplicate_cells and not unexpected_cells and not instance_errors and len(instance_results)==len(expected_cells)
ports_pass=not declaration_errors and not port_errors and port_count==sum(len(x["ports"]) for x in port_doc["instances"])
port_binding_pass=instances_pass and ports_pass
passed=port_binding_pass and all_edge_labels and len(edge_results)==8 and all_edges
payload={
 "artifact_id":"EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001",
 "candidate_id":doc["candidate_id"],
 "status":"OPTICAL_GEOMETRIC_CONNECTIVITY_AND_GDS_COMPONENT_PORT_BINDING_PASS" if passed else "OPTICAL_GEOMETRIC_CONNECTIVITY_OR_GDS_COMPONENT_PORT_BINDING_FAIL",
 "evidence_class":"NUMERICALLY_TESTED",
 "gds":{"path":gds_path.name,"sha256":hashlib.sha256(gds_path.read_bytes()).hexdigest(),"dbu_um":dbu},
 "component_port_manifest":{"path":ports_path.name,"sha256":hashlib.sha256(ports_path.read_bytes()).hexdigest()},
 "gds_component_binding":{"passed":port_binding_pass,"instance_count":len(instance_results),
   "expected_instance_count":len(expected_cells),"physical_port_label_count":port_count,
   "physical_port_marker_count":marker_count,"component_bounds_checked":bounds_checked,
   "missing_cells":missing_cells,"duplicate_cells":duplicate_cells,"unexpected_cells":unexpected_cells,
   "instance_errors":instance_errors,"port_errors":port_errors,"instances":instance_results},
 "edge_endpoint_label_count":sum(len(v) for v in edge_labels.values()),
 "expected_edge_endpoint_count":len(set(expected_names)),
 "missing_edge_labels":missing_labels,"duplicate_edge_labels":duplicate_labels,"unexpected_edge_labels":unexpected_labels,
 "edge_count_expected":len(edges),"edge_results":edge_results,
 "checks":{"gds_component_instances_match_manifest":instances_pass,
   "gds_port_labels_and_markers_match_manifest":ports_pass,
   "gds_component_bounds_match_manifest":bounds_checked==sum(1 for x in port_doc["instances"] if "bbox_um" in x),
   "all_edge_endpoint_labels_match":all_edge_labels,
   "all_edge_corridors_fully_covered":all_edges},
 "claim_boundary":"KLayout independently reads the hierarchical GDS. It checks actual top-level child-cell references, unique component cell identities, component-local port text and marker polygons, transformed global port centers and orientations, and transformed optical-geometry bounds against the manifest. It also checks the eight mapped corridors and edge labels. This verifies geometry-to-declaration binding only: MMI and phase-shifter bodies remain placeholders, and no internal optical behavior, optical performance, DRC/LVS, process compliance, Tian reproduction, or foundry qualification is established."
}
report_path.parent.mkdir(parents=True,exist_ok=True)
report_path.write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
print(payload["status"])
if not passed:
    raise SystemExit("GDS component-port binding or optical connectivity check failed")
