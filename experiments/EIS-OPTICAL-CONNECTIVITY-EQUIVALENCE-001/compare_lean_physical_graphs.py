#!/usr/bin/env python3
"""Compare Lean-exported typed edges with physical component/port declarations."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def read(path):
    return json.loads(Path(path).read_text())

def compare(lean, mapping, manifest):
    errors=[]
    instances={x["instance"]:x for x in manifest["instances"]}
    physical_ports={}
    for inst in manifest["instances"]:
        for port in inst["ports"]:
            physical_ports[f'{inst["instance"]}.{port["name"]}']=port
    lean_edges=lean.get("edges",[])
    if lean.get("schema_version") != "eis.lean-logical-graph.v0.1":
        errors.append("unexpected Lean graph schema")
    if lean.get("edge_count") != len(lean_edges):
        errors.append("Lean edge_count does not match exported edges")
    if len(lean_edges) != len(mapping["expected_edges"]):
        errors.append("Lean edge count differs from physical edge count")
    def ident(ep):
        return f'{ep["instance"]}.{ep["port"]}'
    lean_pairs=[]
    for i,edge in enumerate(lean_edges):
        src,dst=edge["source"],edge["target"]
        s,d=ident(src),ident(dst)
        lean_pairs.append((s,d))
        if src.get("kind") != "optical" or dst.get("kind") != "optical":
            errors.append(f"Lean edge {i}: non-optical endpoint in optical MZI graph")
        if src.get("direction") != "output" or dst.get("direction") != "input":
            errors.append(f"Lean edge {i}: direction is not output-to-input")
        if s not in physical_ports:
            errors.append(f"Lean edge {i}: source port absent from physical manifest: {s}")
        if d not in physical_ports:
            errors.append(f"Lean edge {i}: target port absent from physical manifest: {d}")
    physical_pairs=[(e["from"],e["to"]) for e in mapping["expected_edges"]]
    if len(set(lean_pairs)) != len(lean_pairs):
        errors.append("duplicate directed edge in Lean graph")
    if len(set(physical_pairs)) != len(physical_pairs):
        errors.append("duplicate directed edge in physical mapping")
    if set(lean_pairs) != set(physical_pairs):
        errors.append("Lean directed edge set differs from physical endpoint mapping")
    # Confirm that Lean endpoint identities resolve to the exact declared component instance.
    for pair in lean_pairs:
        for endpoint in pair:
            inst,port=endpoint.rsplit(".",1)
            if inst not in instances or endpoint not in physical_ports:
                errors.append(f"unresolved physical component/port identity: {endpoint}")
    return {
      "schema_version":"eis.lean-physical-graph-comparison.v0.1",
      "status":"LEAN_PHYSICAL_GRAPH_EDGE_IDENTITY_PASS" if not errors else "LEAN_PHYSICAL_GRAPH_EDGE_IDENTITY_FAIL",
      "evidence_class":"NUMERICALLY_TESTED",
      "lean_graph_schema":lean.get("schema_version"),
      "lean_edge_count":len(lean_edges),
      "physical_edge_count":len(physical_pairs),
      "matched_directed_edge_count":len(set(lean_pairs)&set(physical_pairs)),
      "all_directed_edges_match":not errors,
      "errors":errors,
      "claim_boundary":"Checks exact directed endpoint identity and typed output-to-input optical edges against the physical manifest. Does not prove physical geometry equivalence, optical function, performance, DRC/LVS, or foundry qualification."
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--lean-graph",type=Path,required=True)
    ap.add_argument("--mapping",type=Path,required=True)
    ap.add_argument("--ports",type=Path,required=True)
    ap.add_argument("--report",type=Path,required=True)
    a=ap.parse_args()
    report=compare(read(a.lean_graph),read(a.mapping),read(a.ports))
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(report["status"])
    if report["errors"]:
        raise SystemExit("\n".join(report["errors"]))

if __name__=="__main__":
    main()
