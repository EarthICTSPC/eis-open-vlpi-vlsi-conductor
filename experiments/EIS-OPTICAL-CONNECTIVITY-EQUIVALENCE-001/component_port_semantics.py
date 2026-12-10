"""Validate logical edge endpoints against explicit component-port declarations."""
from __future__ import annotations
import json
from pathlib import Path

def load_json(path):
    return json.loads(Path(path).read_text())

def validate(mapping, manifest, tol=1e-9):
    errors=[]
    instances={item["instance"]:item for item in manifest.get("instances",[])}
    ports={}
    for item in manifest.get("instances",[]):
        for port in item.get("ports",[]):
            key=f'{item["instance"]}.{port["name"]}'
            if key in ports:
                errors.append(f"duplicate port identity: {key}")
            ports[key]=port
            if "bbox_um" in item:
                x,y=port["center_um"]; x1,y1,x2,y2=item["bbox_um"]
                on_boundary=(abs(x-x1)<=tol or abs(x-x2)<=tol or abs(y-y1)<=tol or abs(y-y2)<=tol)
                inside=(x1-tol<=x<=x2+tol and y1-tol<=y<=y2+tol)
                if not (inside and on_boundary):
                    errors.append(f"port is not on declared component boundary: {key}")
    def near(a,b):
        return len(a)==2 and len(b)==2 and abs(float(a[0])-float(b[0]))<=tol and abs(float(a[1])-float(b[1]))<=tol
    def direction(a,b):
        dx=float(b[0])-float(a[0]); dy=float(b[1])-float(a[1])
        if abs(dx)<=tol and abs(dy)>tol: return 90 if dy>0 else 270
        if abs(dy)<=tol and abs(dx)>tol: return 0 if dx>0 else 180
        return None
    for i,edge in enumerate(mapping.get("expected_edges",[])):
        src,dst=edge["from"],edge["to"]
        if src not in ports:
            errors.append(f"edge {i}: unknown source port {src}")
            continue
        if dst not in ports:
            errors.append(f"edge {i}: unknown target port {dst}")
            continue
        source,target=ports[src],ports[dst]
        if not near(source["center_um"],edge["start_um"]):
            errors.append(f"edge {i}: source endpoint does not match declared port {src}")
        if not near(target["center_um"],edge["end_um"]):
            errors.append(f"edge {i}: target endpoint does not match declared port {dst}")
        travel=direction(edge["start_um"],edge["end_um"])
        if travel is None:
            errors.append(f"edge {i}: unsupported non-axis-aligned or zero-length route")
        else:
            if int(source["orientation_deg"])%360 != travel:
                errors.append(f"edge {i}: source port orientation inconsistent with route: {src}")
            if int(target["orientation_deg"])%360 != (travel+180)%360:
                errors.append(f"edge {i}: target port orientation inconsistent with route: {dst}")
    return errors

def validate_files(mapping_path, manifest_path):
    return validate(load_json(mapping_path),load_json(manifest_path))
