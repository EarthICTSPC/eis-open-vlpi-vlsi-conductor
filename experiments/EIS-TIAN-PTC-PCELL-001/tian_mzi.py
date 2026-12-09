"""Source-traceable, research-reference Tian-style MZI PCell.

This is an optical-topology scaffold, not a reconstruction of Tian's exact
fabricated geometry. Heater dimensions are metadata only in this milestone.
"""

from __future__ import annotations

from functools import partial

import gdsfactory as gf


@gf.cell
def eis_tian_mzi_reference(
    waveguide_width: float = 0.45,
    delta_length: float = 10.0,
    length_y: float = 2.0,
    length_x: float = 0.1,
) -> gf.Component:
    """Return an MZI with a 1x2 MMI splitter and 2x2 MMI combiner.

    The waveguide width is derived from the paper's reported 450 nm SOI core
    width. The path dimensions are generic gdsfactory scaffold values, not
    dimensions reported for Tian et al. The generic PDK layer is not a
    foundry/process mapping.
    """
    cross_section = gf.cross_section.strip(width=waveguide_width)

    # The stock MMI factories otherwise default to a 500 nm strip cross
    # section. Bind both MMI port cross-sections to the same explicit 450 nm
    # research cross-section used by the MZI arms and bends.
    splitter = partial(gf.components.mmi1x2, cross_section=cross_section)
    combiner = partial(gf.components.mmi2x2, cross_section=cross_section)

    component = gf.components.mzi(
        splitter=splitter,
        combiner=combiner,
        port_e1_combiner="o3",
        port_e0_combiner="o4",
        delta_length=delta_length,
        length_y=length_y,
        length_x=length_x,
        cross_section=cross_section,
        add_optical_ports_arms=True,
    )
    component.info["eis_artifact_id"] = "EIS-TIAN-PTC-PCELL-001"
    component.info["source_doi"] = "10.1186/s43074-025-00182-7"
    component.info["geometry_status"] = "ASSUMED_SCAFFOLD_NOT_TIAN_GEOMETRY"
    component.info["waveguide_width_um"] = waveguide_width
    component.info["phase_shifter_control_count_reference"] = 3
    component.info["heater_geometry_status"] = "METADATA_ONLY_NOT_DRAWN"
    component.info["foundry_pdk_mapping"] = False
    return component
