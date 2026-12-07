#!/usr/bin/env python3
"""Deterministic, offline gate evaluation for the Tian Conductor lowering plan."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def evaluate(contract: dict) -> dict:
    policy = contract["execution_policy"]
    assert policy["gui"] is False
    assert policy["cloud_submission_authorized"] is False
    assert policy["flexcompute_credits_authorized"] is False
    assert policy["implicit_material_defaults"] is False
    assert policy["unknown_parameter_substitution"] is False

    arch = contract["source_reported_architecture"]
    assert arch["A_side_mzis"] + arch["shared_B_side_mzis"] == arch["total_mzis"]
    assert arch["total_mzis"] * arch["phase_shifters_per_mzi"] == arch["total_phase_shifter_controls"]
    assert arch["total_mzis"] * (
        arch["internal_mmi_per_mzi"]["one_by_two"] +
        arch["internal_mmi_per_mzi"]["two_by_two"]
    ) == contract["derived_values"]["documented_internal_mmi_instances"]["value"]

    unresolved = contract["required_but_unresolved_inputs"]
    unknowns = sorted(name for name, value in unresolved.items() if value is None)
    stages = []
    for stage in contract["lowering_stages"]:
        missing = [name for name in stage["requires"] if name in unresolved and unresolved[name] is None]
        # Stage requirements not represented by a physical-input field remain
        # externally gated until a corresponding evidence artifact is supplied.
        external = [name for name in stage["requires"] if name not in unresolved]
        if missing:
            status = "BLOCKED_MISSING_INPUTS"
        elif external:
            status = "BLOCKED_MISSING_EVIDENCE"
        else:
            status = "READY_FOR_REVIEW"
        stages.append({
            "stage_id": stage["id"],
            "name": stage["name"],
            "status": status,
            "missing_inputs": missing,
            "missing_evidence": external,
            "cloud_permitted_by_contract": stage["may_run_without_cloud"],
        })

    return {
        "deliverable_id": "EIS-TIAN-CONDUCTOR-LOWERING-001",
        "contract_version": contract["version"],
        "classification": "DETERMINISTIC_CONTRACT_AND_LOWERING_GATE_ONLY",
        "source_reference": contract["reference"],
        "source_reported_architecture": arch,
        "derived_values": contract["derived_values"],
        "unresolved_input_count": len(unknowns),
        "unresolved_inputs": unknowns,
        "lowering_stages": stages,
        "simulation_submitted": False,
        "cloud_calls": 0,
        "flexcompute_credits_spent": 0,
        "foundry_accessed": False,
        "tapeout_ready": False,
        "next_action": "Resolve and provenance the SOI technology overlay before constructing the straight-waveguide ModeSolver model.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    contract = json.loads(args.contract.read_text(encoding="utf-8"))
    result = evaluate(contract)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
