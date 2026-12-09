"""Structural checks for the source-reported Tian PTC logical architecture.

These checks intentionally do not construct a physical netlist or infer port-level
connectivity from the functional block diagram.
"""
from __future__ import annotations

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent


def main() -> None:
    model = yaml.safe_load((ROOT / "logical_topology.yaml").read_text())
    assert model["artifact_id"] == "EIS-TIAN-PTC-PCELL-001"
    assert model["model_kind"] == "source_reported_logical_architecture"

    scope = model["scope"]
    assert scope["logical_architecture_only"] is True
    assert scope["physical_netlist"] is False
    assert scope["physical_port_map"] is False
    assert scope["gds_geometry"] is False

    entities = model["entities"]
    a_count = entities["a_side_mzi_bank"]["count"]
    b_count = entities["shared_b_side_mzi"]["count"]
    output_count = entities["output_channels"]["count"]
    controls = entities["phase_shifter_controls"]
    per_mzi = controls["allocation_per_mzi"]

    assert a_count == 10
    assert b_count == 1
    assert output_count == 10
    assert a_count + b_count == model["invariants"]["total_mzi_count"] == 11
    assert per_mzi["external"] == 1
    assert per_mzi["internal"] == 2
    assert per_mzi["total"] == 3
    assert controls["count"] == model["invariants"]["total_phase_shifter_controls"] == 33
    assert (a_count + b_count) * per_mzi["total"] == controls["count"]
    assert model["invariants"]["controls_per_mzi"] == per_mzi["total"]

    broadcast = model["relationships"]
    assert len(broadcast) == 1
    relation = broadcast[0]
    assert relation["id"] == "shared_b_operand_broadcast"
    assert relation["source"] == "shared_b_side_mzi"
    assert relation["target"] == "a_side_mzi_bank"
    assert relation["relation"] == "broadcast_to_each_a_side_channel"
    assert relation["channel_count"] == output_count

    print("EIS_TIAN_PTC_LOGICAL_TOPOLOGY_PASS")


if __name__ == "__main__":
    main()
