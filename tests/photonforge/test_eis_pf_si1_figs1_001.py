"""Source-traceable Figure S1 functional schematic -> PhotonForge graph test.

Run in the authorized PhotonForge environment:
    python -m pytest -q tests/photonforge/test_eis_pf_si1_figs1_001.py

This is a schematic abstraction fixture, not canonical EIS IR and not a
physical layout. The virtual edges are logical optical relationships only.
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any

import pytest

FIXTURE_PATH = (
    Path(__file__).parent
    / "fixtures"
    / "eis_pf_si1_figs1_test_001.json"
)
EXPECTED_FIXTURE_SHA256 = (
    "2a47615710ed59c3a293bbaa214e9a4ec630805de03db08f1a5853433c2d5c2c"
)
EXPECTED_GRAPH = {
    "instances": [
        "EIS_SI1_ARM_A",
        "EIS_SI1_ARM_B",
        "EIS_SI1_BPD",
        "EIS_SI1_INPUT_MMI",
        "EIS_SI1_LASER",
        "EIS_SI1_OUTPUT_MMI",
        "EIS_SI1_SPLIT_TREE",
    ],
    "external_ports": [],
    "virtual_edges": [
        [["EIS_SI1_ARM_A", "in", 1], ["EIS_SI1_SPLIT_TREE", "arm_a", 1]],
        [["EIS_SI1_ARM_A", "out", 1], ["EIS_SI1_OUTPUT_MMI", "arm_a", 1]],
        [["EIS_SI1_ARM_B", "in", 1], ["EIS_SI1_SPLIT_TREE", "arm_b", 1]],
        [["EIS_SI1_ARM_B", "out", 1], ["EIS_SI1_OUTPUT_MMI", "arm_b", 1]],
        [["EIS_SI1_BPD", "in", 1], ["EIS_SI1_OUTPUT_MMI", "out", 1]],
        [["EIS_SI1_INPUT_MMI", "in", 1], ["EIS_SI1_LASER", "out", 1]],
        [["EIS_SI1_INPUT_MMI", "out", 1], ["EIS_SI1_SPLIT_TREE", "in", 1]],
    ],
}
EXPECTED_GRAPH_SHA256 = (
    "6e4a1d044d532731ac974f21cf2dfc368a082171e87eb77633c86eaa7248381d"
)
KIND_TO_NAME = {
    "optical_source": "EIS_SI1_LASER",
    "mmi_coupler": "EIS_SI1_INPUT_MMI",
    "split_tree": "EIS_SI1_SPLIT_TREE",
    "interferometer_arm": None,
    "mmi_combiner": "EIS_SI1_OUTPUT_MMI",
    "balanced_photodetector": "EIS_SI1_BPD",
}


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def load_fixture() -> dict[str, Any]:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def component_name(node: dict[str, Any]) -> str:
    if node["kind"] == "interferometer_arm":
        return f"EIS_SI1_ARM_{node['id'][-1].upper()}"
    return str(KIND_TO_NAME[node["kind"]])


def validate_fixture(ir: dict[str, Any]) -> None:
    assert ir["fixture_id"] == "EIS-PF-SI1-FIGS1-TEST-001"
    nodes = ir["nodes"]
    node_ids = [node["id"] for node in nodes]
    assert len(node_ids) == len(set(node_ids)), "duplicate node IDs"
    by_id = {node["id"]: node for node in nodes}
    assert set(node["kind"] for node in nodes) <= set(KIND_TO_NAME)

    control_names: list[str] = []
    for node in nodes:
        assert node["ports"] and len(node["ports"]) == len(set(node["ports"]))
        assert len(node["origin"]) == 2
        assert all(isinstance(v, (int, float)) for v in node["origin"])
        control_names.extend(node.get("controls", []))
    assert len(control_names) == len(set(control_names))
    assert set(control_names) == {
        "theta_1", "theta_2", "theta_3",
        "theta_4", "theta_5", "theta_6",
    }

    seen_edges: set[tuple[tuple[str, str], tuple[str, str]]] = set()
    for edge in ir["edges"]:
        assert edge["kind"] == "virtual"
        source, target = edge["source"], edge["target"]
        assert source["node"] in by_id and target["node"] in by_id
        assert source["node"] != target["node"]
        assert source["port"] in by_id[source["node"]]["ports"]
        assert target["port"] in by_id[target["node"]]["ports"]
        pair = tuple(sorted((
            (source["node"], source["port"]),
            (target["node"], target["port"]),
        )))
        assert pair not in seen_edges, "duplicate virtual edge"
        seen_edges.add(pair)

    names = [port["name"] for port in ir["external_ports"]]
    assert len(names) == len(set(names)), "duplicate external port names"
    for port in ir["external_ports"]:
        assert port["node"] in by_id
        assert port["port"] in by_id[port["node"]]["ports"]


def port_geometry(kind: str, port_name: str) -> tuple[tuple[float, float], int]:
    """Assign schematic-only port coordinates; not a physical layout."""
    if kind == "optical_source":
        return (10, 0), 180
    if kind == "mmi_coupler":
        return {
            "in": ((-10, 0), 0),
            "out": ((10, 0), 180),
        }[port_name]
    if kind == "split_tree":
        return {
            "in": ((-10, 0), 0),
            "arm_a": ((10, 5), 180),
            "arm_b": ((10, -5), 180),
        }[port_name]
    if kind == "interferometer_arm":
        return {
            "in": ((-10, 0), 0),
            "out": ((10, 0), 180),
        }[port_name]
    if kind == "mmi_combiner":
        return {
            "arm_a": ((-10, 5), 0),
            "arm_b": ((-10, -5), 0),
            "out": ((10, 0), 180),
        }[port_name]
    if kind == "balanced_photodetector":
        return (-10, 0), 0
    raise ValueError(f"unsupported component kind: {kind}")


def make_schematic_component(pf: Any, node: dict[str, Any]) -> Any:
    name = component_name(node)
    component = pf.Component(name=name)
    spec = pf.virtual_port_spec(num_modes=1, classification="optical")
    port_map = {}
    for port_name in node["ports"]:
        center, direction = port_geometry(node["kind"], port_name)
        port_map[port_name] = pf.Port(center, direction, spec)
    component.add_port(port_map)
    return component


def normalize_netlist(netlist: dict[str, Any]) -> dict[str, Any]:
    instances = netlist.get("instances", [])
    index_to_name = {
        index: reference.component.name
        for index, reference in enumerate(instances)
    }
    assert not netlist.get("ports", {}), "fixture unexpectedly exposed external ports"

    edges = set()
    for endpoint_a, endpoint_b in netlist.get("virtual connections", []):
        a = (index_to_name[endpoint_a[0]], endpoint_a[1], endpoint_a[2])
        b = (index_to_name[endpoint_b[0]], endpoint_b[1], endpoint_b[2])
        edges.add(tuple(sorted((a, b))))
    return {
        "instances": sorted(index_to_name.values()),
        "external_ports": [],
        "virtual_edges": sorted(edges),
    }


def lower_to_photonforge(ir: dict[str, Any], pf: Any) -> tuple[Any, dict[str, Any]]:
    validate_fixture(ir)
    parent = pf.Component(name="EIS_TIAN_SI1_FIGS1_GRAPH_001")
    references: dict[str, Any] = {}

    for node in ir["nodes"]:
        child = make_schematic_component(pf, node)
        reference = pf.Reference(component=child, origin=tuple(node["origin"]))
        parent.add(reference)
        references[node["id"]] = reference

    for edge in ir["edges"]:
        source, target = edge["source"], edge["target"]
        parent.add_virtual_connection(
            references[source["node"]], source["port"],
            references[target["node"]], target["port"],
        )

    for external in ir["external_ports"]:
        parent.add_port(
            references[external["node"]][external["port"]],
            external["name"],
        )

    extracted = parent.get_netlist(
        include_virtual_connections=True,
        suppress_warnings=True,
    )
    return parent, normalize_netlist(extracted)


def test_si1_fixture_is_source_pinned_and_valid() -> None:
    ir = load_fixture()
    validate_fixture(ir)
    assert sha256_json(ir) == EXPECTED_FIXTURE_SHA256
    assert len(ir["nodes"]) == 7
    assert len(ir["edges"]) == 7
    assert len(ir["external_ports"]) == 0


def test_figure_s1_lowers_to_exact_photonforge_graph() -> None:
    pf = pytest.importorskip("photonforge")
    ir = load_fixture()
    _, actual = lower_to_photonforge(ir, pf)
    assert actual == EXPECTED_GRAPH, (
        f"Expected: {canonical_json(EXPECTED_GRAPH)}\n"
        f"Actual:   {canonical_json(actual)}"
    )
    assert sha256_json(actual) == EXPECTED_GRAPH_SHA256

    print("\nEIS-PF-SI1-INGEST-001")
    print("PhotonForge:", getattr(pf, "__version__", "unknown"))
    print("Python:", sys.version.replace("\n", " "))
    print("Platform:", platform.platform())
    print("Fixture SHA256:", sha256_json(ir))
    print("Normalized graph:", canonical_json(actual))
    print("Normalized graph SHA256:", sha256_json(actual))
    print("Figure S1 schematic graph acceptance: PASS")
    print("SI-1 S2-S4 optical response: NOT TESTED")
    print("Physical layout / DRC / PDK validity: NOT TESTED")
