#!/usr/bin/env python3
"""Validate F2 provenance guardrails; this does not validate device physics."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
record = json.loads((HERE / "soi_waveguide_parameters.json").read_text())

required = {
    "silicon_thickness_nm", "box_thickness_um", "waveguide_width_nm",
    "etch_depth_nm", "cladding_stack", "wavelength_range_nm",
    "temperature_C", "polarization_mode", "effective_index_complex",
    "group_index", "propagation_loss", "propagation_loss_uncertainty",
    "bend_loss_model",
}
params = record["device_parameters"]
assert required == set(params), "device parameter schema drift"
for name, item in params.items():
    assert item["evidence_class"] in {
        "SOURCE_REPORTED", "DERIVED", "ASSUMED", "SIMULATED",
        "MEASURED", "UNKNOWN"
    }, f"invalid evidence class for {name}"
    if item["evidence_class"] == "UNKNOWN":
        assert item["value"] is None, f"{name}: UNKNOWN must have null value"

assert record["status"] == "PARTIALLY_SOURCE_REPORTED_STILL_BLOCKED_FOR_PROPAGATION_MODEL"
assert record["model_enablement"]["source_backed_waveguide_transfer_enabled"] is False
assert record["model_enablement"]["f1_assumed_fixtures_may_be_reused_as_device_parameters"] is False

for source in record["literature_context_only"]:
    assert source["source_id"] and source["citation"] and source["url"] and source["locator"]
    assert source["evidence_class"] == "SOURCE_REPORTED"
    assert "ONLY" in source["applicability"]

print("F2_SOI_WAVEGUIDE_SOURCE_REGISTER_GUARDRAILS_PASS")
print("DEVICE_MODEL_STATUS: PARTIALLY_SOURCE_REPORTED_STILL_BLOCKED_FOR_PROPAGATION_MODEL")
