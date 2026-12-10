#!/usr/bin/env python3
"""Render declared MZI connectivity and declared physical placement as SVG.

These are inspection views generated from the same checked JSON declarations.
They are not optical simulations, a Lean AST export, or GDS-derived geometry.
"""
from __future__ import annotations
import argparse, html, json
from pathlib import Path

def esc(value):
    return html.escape(str(value), quote=True)

def endpoint_instance(endpoint):
    return endpoint.rsplit(".", 1)[0] if "." in endpoint else endpoint

def topology_svg(mapping, ports):
    instances = [x["instance"] for x in ports["instances"]]
    x_positions = {"$top": 80, "splitter": 250, "upper_arm": 440,
                   "lower_arm": 440, "phase_shifter": 620, "combiner": 820}
    y_positions = {"$top": 270, "splitter": 270, "upper_arm": 150,
                   "lower_arm": 390, "phase_shifter": 390, "combiner": 270}
    w, h = 1020, 560
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           '<rect width="100%" height="100%" fill="#ffffff"/>',
           '<text x="30" y="34" font-family="sans-serif" font-size="22" font-weight="bold">Declared component / port connectivity</text>',
           '<text x="30" y="57" font-family="sans-serif" font-size="12" fill="#555">Derived from physical_endpoint_mapping.json + component_port_manifest.json</text>']
    for edge in mapping["expected_edges"]:
        a, b = endpoint_instance(edge["from"]), endpoint_instance(edge["to"])
        if a not in x_positions or b not in x_positions:
            raise ValueError(f"Unmapped endpoint instance: {a} or {b}")
        x1,y1=x_positions[a],y_positions[a]; x2,y2=x_positions[b],y_positions[b]
        out.append(f'<path d="M {x1} {y1} L {x2} {y2}" stroke="#2878a8" stroke-width="3" fill="none"/>')
        out.append(f'<text x="{(x1+x2)/2:.1f}" y="{(y1+y2)/2-8:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#174b68">{esc(edge["from"])} → {esc(edge["to"])}</text>')
    labels = {"$top":"TOP I/O", "splitter":"1×2 MMI\nplaceholder",
              "upper_arm":"Upper waveguide", "lower_arm":"Lower waveguide",
              "phase_shifter":"Phase shifter\nplaceholder", "combiner":"2×2 MMI\nplaceholder"}
    for name in instances:
        x,y=x_positions[name],y_positions[name]
        out.append(f'<rect x="{x-72}" y="{y-32}" width="144" height="64" rx="9" fill="#eef4f8" stroke="#31566b" stroke-width="2"/>')
        lines=labels.get(name,name).split("\\n")
        for i,line in enumerate(lines):
            out.append(f'<text x="{x}" y="{y+(i-(len(lines)-1)/2)*16+4}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold">{esc(line)}</text>')
    out += ['<text x="30" y="520" font-family="sans-serif" font-size="12" fill="#8a3b24">DECLARATION VIEW ONLY — not an independently exported Lean graph or optical-function proof</text>', '</svg>']
    return "\n".join(out)+"\n"

def layout_svg(mapping, ports):
    scale=8.0; ox=80; oy=420
    def X(v): return ox+float(v)*scale
    def Y(v): return oy-float(v)*scale
    w,h=900,500
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
         '<rect width="100%" height="100%" fill="#ffffff"/>',
         '<text x="25" y="30" font-family="sans-serif" font-size="21" font-weight="bold">Declared physical placement / routing schematic</text>',
         '<text x="25" y="51" font-family="sans-serif" font-size="12" fill="#555">Coordinates in µm; component bounds and edge corridors from JSON declarations</text>']
    for edge in mapping["expected_edges"]:
        x1,y1=edge["start_um"]; x2,y2=edge["end_um"]
        out.append(f'<line x1="{X(x1)}" y1="{Y(y1)}" x2="{X(x2)}" y2="{Y(y2)}" stroke="#2878a8" stroke-width="{max(2,float(edge["width_um"])*scale)}"/>')
    for inst in ports["instances"]:
        if "bbox_um" in inst:
            x1,y1,x2,y2=inst["bbox_um"]
            out.append(f'<rect x="{X(x1)}" y="{Y(y2)}" width="{(x2-x1)*scale}" height="{(y2-y1)*scale}" fill="#f4e9d6" stroke="#79552c" stroke-width="1.5"/>')
            out.append(f'<text x="{(X(x1)+X(x2))/2}" y="{(Y(y1)+Y(y2))/2+4}" text-anchor="middle" font-family="sans-serif" font-size="10">{esc(inst["instance"])}</text>')
        for port in inst["ports"]:
            x,y=port["center_um"]
            out.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="3.5" fill="#b23b32"/>')
            out.append(f'<text x="{X(x)+5}" y="{Y(y)-5}" font-family="sans-serif" font-size="8">{esc(inst["instance"]+"."+port["name"])}</text>')
    out += ['<text x="25" y="475" font-family="sans-serif" font-size="11" fill="#8a3b24">SCHEMATIC FROM DECLARATIONS — not rendered from GDS polygons; placeholder device bodies</text>', '</svg>']
    return "\n".join(out)+"\n"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--mapping",type=Path,required=True)
    ap.add_argument("--ports",type=Path,required=True)
    ap.add_argument("--output-dir",type=Path,required=True)
    a=ap.parse_args()
    mapping=json.loads(a.mapping.read_text()); ports=json.loads(a.ports.read_text())
    a.output_dir.mkdir(parents=True,exist_ok=True)
    (a.output_dir/"declared_connectivity.svg").write_text(topology_svg(mapping,ports))
    (a.output_dir/"declared_physical_placement.svg").write_text(layout_svg(mapping,ports))
    print("SVG_VISUALIZATION_PASS: declared_connectivity.svg declared_physical_placement.svg")
if __name__=="__main__":
    main()
