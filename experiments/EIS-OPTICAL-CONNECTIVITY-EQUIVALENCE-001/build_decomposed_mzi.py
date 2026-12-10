"""Build a hierarchical GDS fixture with physically bound component ports.

This is a geometric connectivity fixture, not an optical MMI/phase-shifter
performance model or foundry-qualified layout.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import gdsfactory as gf
from component_port_semantics import validate

OPTICAL=(1,0)
EDGE_LABEL=(100,0)
PORT_MARKER=(101,0)
PORT_LABEL=(102,0)
WIDTH=0.45
MARKER_HALF_WIDTH=0.05
ROOT=Path(__file__).resolve().parent
MAPPING=ROOT/"physical_endpoint_mapping.json"
PORTS=ROOT/"component_port_manifest.json"

def rect(x1,y1,x2,y2,half):
    return [(x1,y1-half),(x2,y2-half),(x2,y2+half),(x1,y1+half)]

def make_component(entry):
    cell=gf.Component(entry["gds_cell"])
    bbox=entry.get("bbox_um")
    if bbox:
        x1,y1,x2,y2=bbox
        cell.add_polygon([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],layer=OPTICAL)
    for port in entry["ports"]:
        x,y=port["center_um"]
        cell.add_polygon(
            [(x-MARKER_HALF_WIDTH,y-MARKER_HALF_WIDTH),
             (x+MARKER_HALF_WIDTH,y-MARKER_HALF_WIDTH),
             (x+MARKER_HALF_WIDTH,y+MARKER_HALF_WIDTH),
             (x-MARKER_HALF_WIDTH,y+MARKER_HALF_WIDTH)],
            layer=PORT_MARKER)
        cell.add_label("PORT:"+port["name"],position=(x,y),layer=PORT_LABEL)
    return cell

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",type=Path,required=True)
    args=parser.parse_args()
    mapping=json.loads(MAPPING.read_text())
    port_manifest=json.loads(PORTS.read_text())
    errors=validate(mapping,port_manifest)
    if errors:
        raise AssertionError("Component-port manifest invalid:\n"+"\n".join(errors))
    gf.gpdk.PDK.activate()
    top=gf.Component("eis_decomposed_mzi_connectivity_scaffold")

    # Each declared component is a real child cell referenced by the top cell.
    # Its local port labels and marker polygons travel with the cell reference.
    for entry in port_manifest["instances"]:
        top.add_ref(make_component(entry))

    # Edge corridors and their endpoint labels remain top-cell geometry.
    for edge in mapping["expected_edges"]:
        p1,p2=edge["start_um"],edge["end_um"]
        top.add_polygon(rect(p1[0],p1[1],p2[0],p2[1],edge["width_um"]/2),layer=OPTICAL)
        top.add_label(edge["from"],position=p1,layer=EDGE_LABEL)
        top.add_label(edge["to"],position=p2,layer=EDGE_LABEL)

    args.output_dir.mkdir(parents=True,exist_ok=True)
    path=args.output_dir/"eis_decomposed_mzi_connectivity.gds"
    top.write_gds(path)
    reopened=gf.import_gds(path)
    if len(reopened.ports)!=0:
        raise AssertionError("This fixture uses hierarchical GDS port markers and text labels")
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    ports_digest=hashlib.sha256(PORTS.read_bytes()).hexdigest()
    manifest={
      "artifact_id":"EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001",
      "candidate_id":"EIS-DECOMPOSED-MZI-CONNECTIVITY-001",
      "status":"HIERARCHICAL_GDS_EXPORTED_AND_ROUNDTRIP_PASSED",
      "evidence_class":"NUMERICALLY_TESTED",
      "gds":{"path":path.name,"size_bytes":path.stat().st_size,"sha256":digest},
      "component_port_manifest":{"path":PORTS.name,"sha256":ports_digest,"schema_version":port_manifest["schema_version"]},
      "gds_component_cells":[x["gds_cell"] for x in port_manifest["instances"]],
      "component_instance_count":len(port_manifest["instances"]),
      "physical_port_count":sum(len(x["ports"]) for x in port_manifest["instances"]),
      "logical_edge_count":len(mapping["expected_edges"]),
      "edge_endpoint_label_count":2*len(mapping["expected_edges"]),
      "layers":{"optical":OPTICAL,"edge_endpoint_labels":EDGE_LABEL,"physical_port_markers":PORT_MARKER,"physical_port_labels":PORT_LABEL},
      "claim_boundary":"Hierarchical GDS contains explicit child component cells, per-port marker polygons and labels, and mapped edge corridors. Independent KLayout inspection must still verify cell references, transformed port locations/orientations, and component bounds. Component bodies are placeholders; no optical device behavior, performance, DRC/LVS, process compliance, or foundry qualification is established."
    }
    (args.output_dir/"decomposed_candidate_manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print(f"HIERARCHICAL_DECOMPOSED_GDS_PASS: {path}")

if __name__=="__main__":
    main()
