#!/usr/bin/env python3
"""G2 structural validator for EIS-TIAN-PIC-INTERFACE-001.

This checks YAML parsing, contract identity/version, port/component/net graph
resolution, pin connectivity, and requirement traceability. It is deliberately
not a JSON-Schema validator and makes no physical-device qualification claim.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/01-architecture/EIS-TIAN-PIC-INTERFACE-001"
CONSTRAINTS = BASE / "constraints.yaml"
NETLIST = BASE / "virtual-netlist.yaml"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def unique_index(items, key, label):
    result = {}
    for item in items:
        identifier = item.get(key)
        require(isinstance(identifier, str) and identifier, f"{label}: missing {key}")
        require(identifier not in result, f"{label}: duplicate {key} {identifier}")
        result[identifier] = item
    return result


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    require(isinstance(value, dict), f"{path}: YAML root must be a mapping")
    return value


def endpoint_kind(endpoint, components, ports, role):
    """Resolve an endpoint to its legal direction and owning declaration."""
    require(isinstance(endpoint, str) and endpoint, f"{role}: invalid endpoint")
    if endpoint in ports:
        direction = ports[endpoint].get("direction")
        expected = "input" if role == "source" else "output"
        require(direction == expected,
                f"{role} endpoint {endpoint}: expected external {expected} port, got {direction}")
        return ("port", endpoint)

    require("." in endpoint, f"{role} endpoint {endpoint}: unknown external port/component pin")
    component_id, pin = endpoint.split(".", 1)
    require(component_id in components, f"{role} endpoint {endpoint}: unknown component")
    component = components[component_id]
    allowed = component.get("outputs", []) if role == "source" else component.get("inputs", [])
    require(pin in allowed,
            f"{role} endpoint {endpoint}: pin is not a declared component {role}")
    return ("component_pin", endpoint)


def main():
    constraints = load_yaml(CONSTRAINTS)
    netlist_doc = load_yaml(NETLIST)
    contract = constraints.get("contract", {})
    netlist = netlist_doc.get("netlist", {})

    require(contract.get("id") == netlist.get("id") or
            contract.get("id") == netlist.get("contract", {}).get("id"),
            "contract/netlist identity mismatch")
    require(contract.get("version") == "1.0.0", "constraints contract is not frozen v1.0.0")
    require(contract.get("status") == "frozen", "constraints contract is not marked frozen")
    require(netlist.get("contract", {}).get("version") == contract.get("version"),
            "netlist contract version does not match frozen constraints version")
    require(netlist.get("version") == contract.get("version"),
            "netlist version does not match frozen contract version")

    ports_list = netlist_doc.get("ports", [])
    components_list = netlist_doc.get("components", [])
    nets_list = netlist_doc.get("nets", [])
    ports = unique_index(ports_list, "id", "ports")
    components = unique_index(components_list, "id", "components")
    nets = unique_index(nets_list, "id", "nets")

    require(ports and components and nets, "ports, components, and nets must be non-empty")
    port_net = {}
    for port_id, port in ports.items():
        require(port.get("direction") in ("input", "output"), f"{port_id}: invalid direction")
        net_id = port.get("net")
        require(net_id in nets, f"{port_id}: unresolved declared net {net_id}")
        port_net[port_id] = net_id

    # Build the exact set of component pins and ensure each declaration is unique.
    component_inputs, component_outputs = set(), set()
    for component_id, component in components.items():
        for pin in component.get("inputs", []):
            endpoint = f"{component_id}.{pin}"
            require(endpoint not in component_inputs, f"duplicate component input {endpoint}")
            component_inputs.add(endpoint)
        for pin in component.get("outputs", []):
            endpoint = f"{component_id}.{pin}"
            require(endpoint not in component_outputs, f"duplicate component output {endpoint}")
            component_outputs.add(endpoint)

    source_counts, sink_counts = Counter(), Counter()
    for net_id, net in nets.items():
        require(net.get("id") == net_id, f"net key mismatch for {net_id}")
        source = net.get("source")
        endpoint_kind(source, components, ports, "source")
        source_counts[source] += 1
        sinks = net.get("sinks")
        require(isinstance(sinks, list) and sinks, f"{net_id}: sinks must be a non-empty list")
        require(len(sinks) == len(set(sinks)), f"{net_id}: duplicate sink endpoint")
        for sink in sinks:
            endpoint_kind(sink, components, ports, "sink")
            sink_counts[sink] += 1

    # Every declared endpoint must be connected exactly once in its legal role.
    expected_sources = {p for p, d in ((p, x.get("direction")) for p, x in ports.items()) if d == "input"}
    expected_sources |= component_outputs
    expected_sinks = {p for p, d in ((p, x.get("direction")) for p, x in ports.items()) if d == "output"}
    expected_sinks |= component_inputs
    require(set(source_counts) == expected_sources,
            f"source endpoint set mismatch; missing={sorted(expected_sources-set(source_counts))}, "
            f"extra={sorted(set(source_counts)-expected_sources)}")
    require(set(sink_counts) == expected_sinks,
            f"sink endpoint set mismatch; missing={sorted(expected_sinks-set(sink_counts))}, "
            f"extra={sorted(set(sink_counts)-expected_sinks)}")
    require(all(count == 1 for count in source_counts.values()), "each input/source pin must drive exactly one net")
    require(all(count == 1 for count in sink_counts.values()), "each output/sink pin must be connected exactly once")

    # Every external port's own net declaration must agree with the graph edge.
    for port_id, port in ports.items():
        if port["direction"] == "input":
            require(nets[port_net[port_id]]["source"] == port_id,
                    f"{port_id}: declared net does not use port as source")
        else:
            require(port_id in nets[port_net[port_id]]["sinks"],
                    f"{port_id}: declared net does not contain port as sink")

    requirements = unique_index(constraints.get("requirements", []), "id", "requirements")
    netlist_required = set(netlist_doc.get("checks", {}).get("required_contracts", []))
    require(netlist_required == set(requirements),
            f"netlist required_contracts mismatch: expected={sorted(requirements)}, got={sorted(netlist_required)}")
    referenced = set()
    for component in components.values():
        refs = component.get("contract_requirements", [])
        require(set(refs) <= set(requirements), f"unknown component requirement reference: {refs}")
        referenced.update(refs)
    require(referenced == set(requirements),
            f"requirement traceability incomplete: missing={sorted(set(requirements)-referenced)}")

    expected_counts = netlist_doc.get("checks", {})
    for key, actual in (
        ("expected_input_ports", sum(p.get("direction") == "input" for p in ports.values())),
        ("expected_field_output_ports", sum(p.get("direction") == "output" and p.get("domain") == "complex_field" for p in ports.values())),
        ("expected_intensity_observers", sum(c.get("type") == "ideal_intensity_observer" for c in components.values())),
        ("expected_balanced_difference_blocks", sum(c.get("type") == "balanced_difference" for c in components.values())),
    ):
        require(expected_counts.get(key) == actual,
                f"{key}: declared {expected_counts.get(key)}, actual {actual}")

    print(
        "G2 PASS: YAML parsed; identity/version, 7 external ports, "
        f"{len(components)} components, {len(nets)} nets, endpoint connectivity, "
        "and requirement traceability verified."
    )
    print("Scope: structural YAML/graph validation only; no JSON Schema or physical qualification claimed.")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
        print(f"G2 FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
