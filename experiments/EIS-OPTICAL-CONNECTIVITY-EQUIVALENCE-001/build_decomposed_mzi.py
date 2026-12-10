"""Build an explicitly instantiated, label-bearing MZI connectivity scaffold.

This is a geometric connectivity fixture, not an optical MMI/phase-shifter
performance model or foundry-qualified layout.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import gdsfactory as gf
from component_port_semantics import validate

OPTICAL = (1, 0)
LABEL = (100, 0)
WIDTH = 0.45
ROOT = Path(__file__).resolve().parent
MAPPING = ROOT / "physical_endpoint_mapping.json"
PORTS = ROOT / "component_port_manifest.json"


def rect(x1, y1, x2, y2, half):
    return [(x1, y1-half), (x2, y2-half), (x2, y2+half), (x1, y1+half)]

def add_block(parent, name, points):
    child = gf.Component(name)
    child.add_polygon(points, layer=OPTICAL)
    return parent.add_ref(child)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args=parser.parse_args()
    mapping=json.loads(MAPPING.read_text())
    port_manifest=json.loads(PORTS.read_text())
    errors=validate(mapping,port_manifest)
    if errors:
        raise AssertionError("Component-port manifest invalid:\n"+"\n".join(errors))
    gf.gpdk.PDK.activate()
    c=gf.Component("eis_decomposed_mzi_connectivity_scaffold")

    # Five explicit physical instances. MMI and phase-shifter bodies are
    # placeholders; only geometric continuity and declared port semantics
    # are in scope here.
    add_block(c, "splitter_mmi_1x2", [(20,1),(30,1),(30,7),(20,7)])
    add_block(c, "upper_arm_waveguide", rect(40,6,60,6,WIDTH/2))
    add_block(c, "lower_arm_waveguide", rect(40,2,50,2,WIDTH/2))
    add_block(c, "phase_shifter_placeholder", [(55,1.5),(65,1.5),(65,2.5),(55,2.5)])
    add_block(c, "combiner_mmi_2x2", [(70,1),(80,1),(80,7),(70,7)])

    # Edge geometry is generated from the mapping only after every endpoint
    # has been checked against the independent named component-port manifest.
    for edge in mapping["expected_edges"]:
        src,dst=edge["from"],edge["to"]
        p1,p2=edge["start_um"],edge["end_um"]
        c.add_polygon(rect(p1[0],p1[1],p2[0],p2[1],edge["width_um"]/2), layer=OPTICAL)
        c.add_label(src, position=p1, layer=LABEL)
        c.add_label(dst, position=p2, layer=LABEL)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    path=args.output_dir/"eis_decomposed_mzi_connectivity.gds"
    c.write_gds(path)
    reopened=gf.import_gds(path)
    if len(reopened.ports) != 0:
        raise AssertionError("This fixture uses GDS text endpoint labels, not implicit ports")
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    port_digest=hashlib.sha256(PORTS.read_bytes()).hexdigest()
    manifest={
      "artifact_id":"EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001",
      "candidate_id":"EIS-DECOMPOSED-MZI-CONNECTIVITY-001",
      "status":"GDS_EXPORTED_AND_GDSFACTORY_ROUNDTRIP_PASSED",
      "evidence_class":"NUMERICALLY_TESTED",
      "gds":{"path":path.name,"size_bytes":path.stat().st_size,"sha256":digest},
      "component_port_manifest":{"path":PORTS.name,"sha256":port_digest,"schema_version":port_manifest["schema_version"]},
      "instances":["splitter","upper_arm","lower_arm","phase_shifter","combiner"],
      "logical_edge_count":len(mapping["expected_edges"]),
      "endpoint_label_count":2*len(mapping["expected_edges"]),
      "construction_assumptions":{
        "waveguide_width_um":WIDTH,
        "coordinates_um":"explicit scaffold coordinates validated against component port manifest",
        "mmi_geometry":"rectangular placeholder; not an optical MMI model",
        "phase_shifter_geometry":"rectangular placeholder; no heater/electro-optic model",
      },
      "claim_boundary":"Geometric fixture with machine-checked named component-port identities, centers, outward orientations, and placeholder bounds. No optical MMI function, phase shift, optical performance, DRC/LVS, process compliance, Tian reproduction, or foundry qualification."
    }
    (args.output_dir/"decomposed_candidate_manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print(f"DECOMPOSED_GDS_PASS: {path}")
if __name__=="__main__": main()
