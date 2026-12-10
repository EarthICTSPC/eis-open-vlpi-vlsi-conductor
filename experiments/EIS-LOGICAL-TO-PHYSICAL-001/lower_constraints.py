"""Deterministic, provenance-preserving lowering to a backend-neutral JSON contract."""

from __future__ import annotations

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

import yaml


REQUIRED_CONSTRAINTS = {
    "waveguide_width": "um",
    "minimum_bend_radius": "um",
    "minimum_waveguide_spacing": "um",
}


def positive_decimal(raw: object, constraint_id: str) -> str:
    try:
        value = Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{constraint_id}: value must be a decimal number") from exc
    if not value.is_finite() or value <= 0:
        raise ValueError(f"{constraint_id}: value must be finite and positive")
    return format(value.normalize(), "f")


def lower(source: dict) -> dict:
    if source.get("schema_version") != "eis.physical-constraints.v0.1":
        raise ValueError("Unsupported physical-constraints schema_version")

    source_constraints = {
        item["id"]: item for item in source.get("hard_constraints", [])
    }
    missing = sorted(set(REQUIRED_CONSTRAINTS) - set(source_constraints))
    if missing:
        raise ValueError(f"Missing required hard constraints: {', '.join(missing)}")

    lowered_constraints = []
    for constraint_id, expected_unit in REQUIRED_CONSTRAINTS.items():
        item = source_constraints[constraint_id]
        if item.get("unit") != expected_unit:
            raise ValueError(f"{constraint_id}: expected unit {expected_unit}")
        evidence = item.get("evidence")
        if evidence not in {"SOURCE_REPORTED", "DERIVED", "ASSUMED"}:
            raise ValueError(f"{constraint_id}: missing/unsupported evidence class")
        lowered_constraints.append(
            {
                "id": constraint_id,
                "value": positive_decimal(item.get("value"), constraint_id),
                "unit": expected_unit,
                "evidence": evidence,
                "rationale": item.get("rationale", ""),
                "lowering_status": (
                    "CONSTRUCTION_INPUT_ONLY"
                    if constraint_id == "waveguide_width"
                    else "NOT_ENFORCED_BY_INITIAL_BACKEND"
                ),
            }
        )

    return {
        "schema_version": "eis.backend-neutral-physical-constraints.v0.1",
        "artifact_id": source["artifact_id"],
        "profile_id": source["profile_id"],
        "profile_status": source["profile_status"],
        "units": {"length": "um"},
        "hard_constraints": lowered_constraints,
        "backend_scaffold_parameters": source.get("backend_scaffold_parameters", {}),
        "unknowns": list(source.get("unknowns", [])),
        "objectives": list(source.get("objectives", [])),
        "resource_policy": source.get("resource_policy", {}),
        "lowering_policy": {
            "deterministic": True,
            "preserve_evidence_classes": True,
            "invented_values": False,
            "physical_rule_validation": "NOT_PERFORMED_IN_THIS_MILESTONE",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    source = yaml.safe_load(args.input.read_text())
    lowered = lower(source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(lowered, indent=2, sort_keys=True) + "\n")
    print(f"CONSTRAINT_LOWERING_PASS: {args.output}")


if __name__ == "__main__":
    main()
