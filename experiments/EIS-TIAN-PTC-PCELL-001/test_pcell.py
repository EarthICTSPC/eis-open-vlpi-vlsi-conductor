"""Headless GDS export/reopen checks for the Tian MZI reference PCell."""

from __future__ import annotations

import tempfile
from pathlib import Path

import gdsfactory as gf
import yaml

from tian_mzi import eis_tian_mzi_reference


ROOT = Path(__file__).resolve().parent


def main() -> None:
    manifest = yaml.safe_load((ROOT / "parameters.yaml").read_text())
    assert manifest["artifact_id"] == "EIS-TIAN-PTC-PCELL-001"
    topology = manifest["source_reported"]["topology"]
    assert topology["mzi_count_total"] == 11
    assert topology["phase_shifter_control_count_total"] == 33
    assert topology["phase_shifter_arrangement"]["external_per_mzi"] == 1
    assert topology["phase_shifter_arrangement"]["internal_per_mzi"] == 2
    assert topology["optical_channels"]["output_channel_count"] == 10
    assert topology["optical_channels"]["shared_b_input_broadcast_to_a_channels"] is True
    assert manifest["pcell"]["heater_geometry"]["drawn_in_gds"] is False

    # This research scaffold has no foundry PDK. Activate gdsfactory's
    # generic PDK solely to resolve generic bend/layer defaults for CI.
    gf.gpdk.PDK.activate()

    component = eis_tian_mzi_reference()
    assert len(component.ports) >= 2, "PCell must expose optical ports."
    assert component.dxsize > 0 and component.dysize > 0, "PCell geometry must be non-empty."

    with tempfile.TemporaryDirectory(prefix="eis-tian-pcell-") as temp_dir:
        gds_path = Path(temp_dir) / "eis_tian_mzi_reference.gds"
        component.write_gds(gds_path)
        assert gds_path.is_file() and gds_path.stat().st_size > 0

        reopened = gf.import_gds(gds_path)
        assert reopened.dxsize > 0 and reopened.dysize > 0, "Reopened GDS geometry is empty."
        assert len(reopened.ports) >= 2, "Optical ports did not survive GDS round-trip."

    print("EIS_TIAN_MZI_PCELL_GDS_ROUNDTRIP_PASS")


if __name__ == "__main__":
    main()
