#!/usr/bin/env python3
"""Provenance gate for the Tian SOI technology overlay; does not build or run a solver."""
from __future__ import annotations
import argparse, json
from pathlib import Path

REQUIRED = (
    "operating_wavelength_um",
    "polarization_and_mode_convention",
    "silicon_dispersion_and_loss_model",
    "buried_oxide_thickness_and_material_model",
    "top_cladding_thickness_and_material_model",
    "substrate_extent_and_material_model",
    "ambient_material_model",
    "core_profile_and_etch_depth",
)
ACCEPTED_EVIDENCE = {"SOURCE_REPORTED", "MEASURED", "ASSUMED"}

def evaluate(overlay: dict) -> dict:
    policy = overlay["policy"]
    if policy["implicit_defaults_allowed"] or policy["unknown_substitution_allowed"]:
        raise ValueError("Overlay policy must prohibit implicit defaults and unknown substitution.")
    if policy["cloud_submission_authorized"] or policy["flexcompute_credits_authorized"]:
        raise ValueError("This offline overlay gate must not authorize cloud work or paid credits.")
    fields = overlay["fields"]
    missing, invalid = [], []
    for name in REQUIRED:
        item = fields.get(name)
        if not isinstance(item, dict) or item.get("value") is None:
            missing.append(name)
            continue
        if item.get("evidence") not in ACCEPTED_EVIDENCE or not item.get("source"):
            invalid.append(name)
    ready = not missing and not invalid
    return {
        "overlay_id": overlay["overlay_id"],
        "overlay_version": overlay["version"],
        "classification": "PROVENANCE_GATE_ONLY",
        "status": "READY_FOR_HUMAN_REVIEW" if ready else "BLOCKED_INCOMPLETE_PROVENANCE",
        "required_field_count": len(REQUIRED),
        "missing_fields": missing,
        "invalid_provenance_fields": invalid,
        "solver_model_generated": False,
        "solver_executed": False,
        "cloud_calls": 0,
        "flexcompute_credits_spent": 0,
        "next_action": "Review the provenance-complete overlay before generating a local ModeSolver model." if ready else "Populate each field only from an identified source or an explicitly documented assumption; do not infer or default missing values."
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--overlay", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(json.loads(args.overlay.read_text(encoding="utf-8")))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
