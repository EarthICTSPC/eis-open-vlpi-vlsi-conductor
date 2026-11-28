"""Deterministic EIS test-IR -> PhotonForge graph lowering acceptance.

Run only in an authorized environment with PhotonForge installed:
    python -m pytest -q tests/photonforge/test_eis_pf_lowering_001.py

EIS-PF-IR-TEST-001 is a local test fixture, not the canonical EIS IR schema.
This test validates schematic graph construction only.
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from typing import Any

import pytest


IR: dict[str, Any] = {
    "ir_id": "EIS-PF-IR-TEST-001",
    "nodes": [
        {"id": "splitter_A", "kind": "ideal_3port_splitter", "origin": [0, 0]},
        {"id": "splitter_B", "kind": "ideal_3port_splitter", "origin": [30, 0]},
    ],
    "edges": [
        {
            "source": {"node": "splitter_A", "port": "out1"},
            "target": {"node": "splitter_B", "port": "in"},
            "kind": "virtual",
        }
    ],
    "external_ports": [
        {"name": "A_IN", "node": "splitter_A", "port": "in"},
        {"name": "A_OUT", "node": "splitter_A", "port": "out2"},
        {"name": "B_OUT", "node": "splitter_B", "port": "out1"},
        {"name": "B_AUX", "node": "splitter_B", "port": "out2"},
    ],
}

EXPECTED_NODES = {"splitter_A", "splitter_B"}
EXPECTED_PORTS = {
    "A_IN": ("EIS_SPLITTER_A", "in", 1),
    "A_OUT": ("EIS_SPLITTER_A", "out2", 1),
    "B_OUT": ("EIS_SPLITTER_B", "out1", 1),
    "B_AUX": ("EIS_SPLITTER_B", "out2", 1),
}
EXPECTED_EDGES = {
    tuple(sorted((
        ("EIS_SPLITTER_A", "out1", 1),
        ("EIS_SPLITTER_B", "in", 1),
    )))
}


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def validate_ir(ir: dict[str, Any]) -> None:
    assert ir.get("ir_id") == "EIS-PF-IR-TEST-001"
    nodes = ir.get("nodes")
    assert isinstance(nodes, list) and nodes

    node_ids = [node["id"] for node in nodes]
    assert len(node_ids) == len(set(node_ids)), "duplicate node IDs"
    node_id_set = set(node_ids)

    for node in nodes:
        assert node["kind"] == "ideal_3port_splitter"
        assert len(node["origin"]) == 2
        assert all(isinstance(v, (int, float)) for v in node["origin"])

    for edge in ir.get("edges", []):
        assert edge["kind"] == "virtual"
        source, target = edge["source"], edge["target"]
        assert source["node"] in node_id_set
        assert target["node"] in node_id_set
        assert source["node"] != target["node"]
        assert source["port"] in {"in", "out1", "out2"}
        assert target["port"] in {"in", "out1", "out2"}

    external = ir.get("external_ports", [])
    names = [item["name"] for item in external]
    assert len(names) == len(set(names)), "duplicate external port names"
    for item in external:
        assert item["node"] in node_id_set
        assert item["port"] in {"in", "out1", "out2"}


def make_splitter(pf: Any, name: str) -> Any:
    spec = pf.virtual_port_spec(num_modes=1, classification="optical")
    component = pf.Component(name=name)
    component.add_port({
        "in": pf.Port((-10, 0), 0, spec),
        "out1": pf.Port((10, 0), 180, spec),
        "out2": pf.Port((0, 10), 270, spec),
    })
    component.add_model(
        pf.PowerSplitterModel(
            t=2**-0.5,
            i=0,
            r0=0,
            r1=0,
            ports=("in", "out1", "out2"),
        ),
        model_name=name + "_MODEL",
        set_active=True,
    )
    return component


def lower_ir_to_photonforge(ir: dict[str, Any], pf: Any) -> tuple[Any, dict[str, Any]]:
    """Lower the small test IR using explicit graph operations only."""
    validate_ir(ir)

    parent = pf.Component(name="EIS_IR_LOWERED_PF_001")
    references: dict[str, Any] = {}
    component_names: dict[str, str] = {}

    for node in ir["nodes"]:
        suffix = "A" if node["id"] == "splitter_A" else "B"
        child_name = f"EIS_SPLITTER_{suffix}"
        child = make_splitter(pf, child_name)
        reference = pf.Reference(
            component=child,
            origin=tuple(node["origin"]),
        )
        parent.add(reference)
        references[node["id"]] = reference
        component_names[node["id"]] = child_name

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


def normalize_netlist(netlist: dict[str, Any]) -> dict[str, Any]:
    instances = netlist.get("instances", [])
    index_to_component = {
        index: reference.component.name
        for index, reference in enumerate(instances)
    }

    ports = set()
    for (index, child_port, mode_count), external_name in (
        netlist.get("ports", {}).items()
    ):
        ports.add((
            external_name,
            index_to_component[index],
            child_port,
            mode_count,
        ))

    virtual_edges = set()
    for endpoint_a, endpoint_b in netlist.get("virtual connections", []):
        a = (
            index_to_component[endpoint_a[0]],
            endpoint_a[1],
            endpoint_a[2],
        )
        b = (
            index_to_component[endpoint_b[0]],
            endpoint_b[1],
            endpoint_b[2],
        )
        virtual_edges.add(tuple(sorted((a, b))))

    return {
        "instances": sorted(index_to_component.values()),
        "external_ports": sorted(ports),
        "virtual_edges": sorted(virtual_edges),
    }


def expected_normalized_graph() -> dict[str, Any]:
    return {
        "instances": ["EIS_SPLITTER_A", "EIS_SPLITTER_B"],
        "external_ports": sorted(
            (name, component, port, mode)
            for name, (component, port, mode) in EXPECTED_PORTS.items()
        ),
        "virtual_edges": sorted(EXPECTED_EDGES),
    }


def test_fixture_is_canonical_and_stable() -> None:
    validate_ir(IR)
    assert sha256_json(IR) == sha256_json(json.loads(canonical_json(IR)))
    assert {node["id"] for node in IR["nodes"]} == EXPECTED_NODES


def test_ir_lowers_to_exact_photonforge_graph() -> None:
    pf = pytest.importorskip("photonforge")
    _, actual = lower_ir_to_photonforge(IR, pf)
    expected = expected_normalized_graph()

    assert actual == expected, (
        "PhotonForge graph differs from expected EIS semantic graph.\n"
        f"Expected: {canonical_json(expected)}\n"
        f"Actual:   {canonical_json(actual)}"
    )

    graph_hash = sha256_json(actual)
    print("\nEIS-PF-LOWERING-001")
    print("PhotonForge:", getattr(pf, "__version__", "unknown"))
    print("Python:", sys.version.replace("\n", " "))
    print("Platform:", platform.platform())
    print("Fixture SHA256:", sha256_json(IR))
    print("Normalized graph:", canonical_json(actual))
    print("Normalized graph SHA256:", graph_hash)
    print("Schematic graph acceptance: PASS")
    print("Optical response: NOT TESTED")
    print("Physical validity: NOT TESTED")
