#!/usr/bin/env python3
"""Fail-closed PIC101 JSON/Lean fixture consistency and graph checks.

The JSON intent is the canonical authored fixture. The Lean declaration is
parsed only for its explicit literal component/port/connection rows; this
checker does not parse or prove Lean. Lean's own build remains authoritative
for theorem checking.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import deque
from pathlib import Path
from typing import Any


def validate_intent(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    components = data.get("components", [])
    ports = data.get("ports", [])
    connections = data.get("connections", [])

    component_ids = [x.get("id") for x in components]
    port_ids = [x.get("id") for x in ports]
    if len(component_ids) != len(set(component_ids)):
        errors.append("DUPLICATE_COMPONENT_ID")
    if len(port_ids) != len(set(port_ids)):
        errors.append("DUPLICATE_PORT_ID")

    component_set = set(component_ids)
    port_by_id: dict[str, dict[str, Any]] = {}
    for port in ports:
        pid = port.get("id")
        if port.get("component") not in component_set:
            errors.append("ORPHAN_PORT_OWNER")
        if pid in port_by_id:
            continue
        port_by_id[pid] = port

    edges: set[tuple[str, str]] = set()
    for connection in connections:
        src_id, dst_id = connection.get("from"), connection.get("to")
        if src_id not in port_by_id or dst_id not in port_by_id:
            errors.append("MISSING_CONNECTION_ENDPOINT")
            continue
        src, dst = port_by_id[src_id], port_by_id[dst_id]
        if src.get("direction") != "OUT" or dst.get("direction") != "IN":
            errors.append("DIRECTION_MISMATCH")
        if src.get("optical_type") != dst.get("optical_type"):
            errors.append("OPTICAL_TYPE_MISMATCH")
        if src.get("component") == dst.get("component"):
            errors.append("SAME_COMPONENT_CONNECTION")
        edges.add((src["component"], dst["component"]))

    topology = data.get("topology", {})
    splitter = topology.get("splitter_component", "C_SPLIT")
    arms = topology.get("arm_components", ["C_ARM_A", "C_ARM_B"])
    recombiner = topology.get("recombiner_component", "C_COMBINE")

    def has_path(start: str, target: str) -> bool:
        seen = {start}
        queue = deque([start])
        adjacency: dict[str, set[str]] = {}
        for source, destination in edges:
            adjacency.setdefault(source, set()).add(destination)
        while queue:
            node = queue.popleft()
            if node == target:
                return True
            for nxt in adjacency.get(node, set()):
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return False

    if len(arms) != 2 or arms[0] == arms[1]:
        errors.append("TWO_DISTINCT_ARMS_NOT_DECLARED")
    else:
        for arm in arms:
            if arm not in component_set:
                errors.append("ARM_COMPONENT_MISSING")
            elif not has_path(splitter, arm) or not has_path(arm, recombiner):
                errors.append("ARM_ROUTE_MISSING")

    input_port = data.get("boundary", {}).get("input_port", "P_IN")
    output_port = data.get("boundary", {}).get("output_port", "P_OUT")
    if input_port not in port_by_id or output_port not in port_by_id:
        errors.append("MISSING_BOUNDARY_PORT")
    else:
        if port_by_id[input_port].get("direction") != "OUT":
            errors.append("INVALID_INPUT_BOUNDARY_DIRECTION")
        if port_by_id[output_port].get("direction") != "IN":
            errors.append("INVALID_OUTPUT_BOUNDARY_DIRECTION")

        starts = {port_by_id[input_port]["component"]}
        target = port_by_id[output_port]["component"]
        adjacency: dict[str, set[str]] = {}
        for a, b in edges:
            adjacency.setdefault(a, set()).add(b)
        seen = set(starts)
        queue = deque(starts)
        while queue:
            node = queue.popleft()
            for nxt in adjacency.get(node, set()):
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        if target not in seen:
            errors.append("BOUNDARY_DISCONNECTED")

    return sorted(set(errors))


def _section(source: str, name: str) -> str:
    match = re.search(rf"^  {name} := \[(.*?)^  \]", source, re.M | re.S)
    if not match:
        raise ValueError(f"Lean fixture section not found: {name}")
    return match.group(1)


def lean_projection(source: str) -> dict[str, list[dict[str, str]]]:
    components = [
        {"id": a, "kind": b}
        for a, b in re.findall(r'⟨"([^"]+)", "([^"]+)"⟩', _section(source, "components"))
    ]
    ports = [
        {"id": a, "component": b, "direction": {"input": "IN", "output": "OUT"}[c], "optical_type": d.upper()}
        for a, b, c, d in re.findall(
            r'⟨"([^"]+)", "([^"]+)", \.(input|output), \.(te|tm)⟩',
            _section(source, "ports"),
        )
    ]
    connections = [
        {"from": a, "to": b}
        for a, b in re.findall(r'⟨"([^"]+)", "([^"]+)"⟩', _section(source, "connections"))
    ]
    return {"components": components, "ports": ports, "connections": connections}


def check_consistency(json_path: Path, lean_path: Path) -> list[str]:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    lean = lean_projection(lean_path.read_text(encoding="utf-8"))
    mismatches = []
    for key in ("components", "ports", "connections"):
        if data.get(key) != lean[key]:
            mismatches.append(f"JSON_LEAN_{key.upper()}_MISMATCH")
    return mismatches


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", default="research/architecture/fixtures/pic101-mzi-intent-001.json")
    parser.add_argument("--lean", default="formal/EIS/PIC101/MZIIntent.lean")
    args = parser.parse_args()
    json_path, lean_path = Path(args.json), Path(args.lean)
    data = json.loads(json_path.read_text(encoding="utf-8"))
    errors = validate_intent(data)
    errors.extend(check_consistency(json_path, lean_path))
    if errors:
        print("PIC101 validation: FAIL")
        for error in sorted(set(errors)):
            print(f"- {error}")
        return 1
    print("PIC101 JSON/Lean structural consistency: PASS")
    print("Note: this is a fixture consistency check, not Lean proof or physical qualification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
