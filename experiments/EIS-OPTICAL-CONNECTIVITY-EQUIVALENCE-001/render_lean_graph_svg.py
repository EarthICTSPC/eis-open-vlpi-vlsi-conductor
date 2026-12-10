#!/usr/bin/env python3
"""Render the machine-exported Lean logical graph as an SVG inspection view.

The JSON input is emitted by the Lean executable. This renderer does not
reconstruct the logical graph from Python declarations.
"""
from __future__ import annotations
import argparse
import html
import json
from pathlib import Path

POSITIONS = {
    "$top": (90, 270),
    "splitter": (280, 270),
    "upper_arm": (480, 145),
    "lower_arm": (480, 395),
    "phase_shifter": (680, 395),
    "combiner": (870, 270),
}

def esc(value):
    return html.escape(str(value), quote=True)

def render_svg(graph):
    if graph.get("schema_version") != "eis.lean-logical-graph.v0.1":
        raise ValueError("Unsupported Lean graph schema")
    edges = graph.get("edges")
    if not isinstance(edges, list) or len(edges) != graph.get("edge_count"):
        raise ValueError("Lean graph edge_count does not match exported edges")
    instances = sorted({e[k]["instance"] for e in edges for k in ("source", "target")})
    unknown = sorted(set(instances) - set(POSITIONS))
    if unknown:
        raise ValueError(f"No SVG positions for Lean instances: {unknown}")
    w, h = 1080, 560
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="#2878a8"/></marker></defs>',
        '<rect width="100%" height="100%" fill="#fff"/>',
        '<text x="28" y="34" font-family="sans-serif" font-size="22" font-weight="bold">Lean-exported logical MZI graph</text>',
        f'<text x="28" y="57" font-family="sans-serif" font-size="12" fill="#555">Graph {esc(graph.get("graph_id", "unknown"))} · {len(edges)} typed directed edges · {esc(graph["schema_version"])}</text>',
    ]
    for edge in edges:
        s, t = edge["source"], edge["target"]
        x1, y1 = POSITIONS[s["instance"]]
        x2, y2 = POSITIONS[t["instance"]]
        out.append(f'<path d="M {x1} {y1} L {x2} {y2}" stroke="#2878a8" stroke-width="3" fill="none" marker-end="url(#arrow)"/>')
        label = f'{s["instance"]}.{s["port"]} → {t["instance"]}.{t["port"]}'
        lx, ly = (x1+x2)/2, (y1+y2)/2-9
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#174b68">{esc(label)}</text>')
    labels = {
        "$top": "TOP I/O",
        "splitter": "1×2 MMI placeholder",
        "upper_arm": "Upper waveguide",
        "lower_arm": "Lower waveguide",
        "phase_shifter": "Phase shifter placeholder",
        "combiner": "2×2 MMI placeholder",
    }
    for name in instances:
        x, y = POSITIONS[name]
        out.append(f'<rect x="{x-78}" y="{y-28}" width="156" height="56" rx="9" fill="#eef4f8" stroke="#31566b" stroke-width="2"/>')
        out.append(f'<text x="{x}" y="{y+4}" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="bold">{esc(labels.get(name, name))}</text>')
    out += [
        '<text x="28" y="520" font-family="sans-serif" font-size="12" fill="#8a3b24">SOURCE: LEAN JSON EXPORT — visualization only; not an optical-function or foundry-qualification proof</text>',
        '</svg>',
    ]
    return "\n".join(out) + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lean-graph", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    graph = json.loads(args.lean_graph.read_text())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_svg(graph))
    print("LEAN_GRAPH_SVG_PASS")

if __name__ == "__main__":
    main()
