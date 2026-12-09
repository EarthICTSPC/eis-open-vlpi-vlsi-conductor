"""Structural checks for the source-reported Tian PTC logical topology.

This validates counts and stated functional relationships only. It deliberately
does not invent a routed connectivity graph, port IDs, or physical coordinates.
"""
from __future__ import annotations

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent


def main() -> None:
    manifest = yaml.safe_load((ROOT / "parameters.yaml").read_text())
    assert manifest["artifact_id"] == "EIS-TIAN-PTC-PCELL-001"

    source = manifest["source_reported"]
    topology = source["topology"]
    channels = topology["optical_channels"]
    controls = topology["phase_shifter_arrangement"]

    # Architecture and MZI-count invariants.
    assert topology["architecture"] == "10x1 photonic transformer chip"
    total = topology["mzi_count_total"]
    a_side = topology["a_side_mzi_count"]
    shared_b = topology["shared_b_side_mzi_count"]
    assert (total, a_side, shared_b) == (11, 10, 1)
    assert total == a_side + shared_b

    # Control-count invariants: one external + two internal per MZI.
    per_mzi = topology["phase_shifter_controls_per_mzi"]
    control_total = topology["phase_shifter_control_count_total"]
    assert (controls["external_per_mzi"], controls["internal_per_mzi"]) == (1, 2)
    assert per_mzi == controls["external_per_mzi"] + controls["internal_per_mzi"]
    assert control_total == total * per_mzi == 33

    # Functional channel relationship; not a physical port map.
    assert channels["output_channel_count"] == 10
    assert channels["output_channel_count"] == a_side
    assert channels["shared_b_input_broadcast_to_a_channels"] is True

    # The source identifies these MMI types and their 50:50 function.
    assert topology["mmi_types_per_mzi"] == ["1x2", "2x2"]
    assert topology["mmi_function"] == "50:50 beam splitter/combiner"

    # Evidence-boundary guards: no guessed heater polygons or routed port graph.
    assert manifest["pcell"]["heater_geometry"]["drawn_in_gds"] is False
    unknowns = set(manifest["unknowns"])
    assert "Exact external chip port coordinates and complete routed 10x1 interconnect geometry." in unknowns
    assert "Exact waveguide routing and arm path lengths." in unknowns
    assert "Foundry layer map, design rules, and process corners." in unknowns

    print("EIS_TIAN_PTC_LOGICAL_TOPOLOGY_VALIDATION_PASS")


if __name__ == "__main__":
    main()
