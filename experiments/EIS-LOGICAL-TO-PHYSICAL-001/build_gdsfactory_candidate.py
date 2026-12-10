"""Build one generic EIS MZI layout candidate; no Tian geometry is claimed."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from functools import partial
from pathlib import Path

import gdsfactory as gf


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_constraint(document: dict, constraint_id: str) -> dict:
    for item in document["hard_constraints"]:
        if item["id"] == constraint_id:
            return item
    raise ValueError(f"Missing lowered constraint: {constraint_id}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--constraints", required=True, type=Path)
    parser.add_argument("--source-constraints", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    lowered = json.loads(args.constraints.read_text())
    if lowered.get("schema_version") != "eis.backend-neutral-physical-constraints.v0.1":
        raise ValueError("Unsupported backend-neutral constraint schema")
    if lowered.get("resource_policy", {}).get("cloud_solver") is not False:
        raise ValueError("This experiment is restricted to local/offline execution")
    if lowered.get("resource_policy", {}).get("flexcredits_budget") != 0:
        raise ValueError("FlexCredits budget must remain zero")

    width = float(find_constraint(lowered, "waveguide_width")["value"])
    scaffold = lowered.get("backend_scaffold_parameters", {})
    delta_length = float(scaffold["delta_length"]["value"])
    length_y = float(scaffold["length_y"]["value"])
    length_x = float(scaffold["length_x"]["value"])

    # Use only gdsfactory's generic PDK. This is not a foundry process mapping.
    gf.gpdk.PDK.activate()
    cross_section = gf.cross_section.strip(width=width)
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
    if len(component.ports) < 2:
        raise AssertionError("Candidate must expose at least two optical ports")
    if component.dxsize <= 0 or component.dysize <= 0:
        raise AssertionError("Candidate geometry must have positive dimensions")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    gds_path = args.output_dir / "eis_generic_mzi_candidate.gds"
    component.write_gds(gds_path)
    if not gds_path.is_file() or gds_path.stat().st_size == 0:
        raise AssertionError("GDS export did not produce a non-empty file")

    reopened = gf.import_gds(gds_path)
    if reopened.dxsize <= 0 or reopened.dysize <= 0:
        raise AssertionError("Reopened GDS geometry is empty")
    if len(reopened.ports) < 2:
        raise AssertionError("Reopened GDS does not retain the expected ports")

    manifest = {
        "artifact_id": "EIS-LOGICAL-TO-PHYSICAL-001",
        "candidate_id": "EIS-GENERIC-MZI-CANDIDATE-001",
        "status": "GDS_EXPORTED_AND_GDSFACTORY_ROUNDTRIP_PASSED",
        "claim_boundary": (
            "Generic EIS MZI scaffold only; not a Tian chip reproduction, "
            "foundry-qualified layout, or optical-performance result."
        ),
        "evidence_class": "SIMULATED",
        "software": {
            "python": platform.python_version(),
            "gdsfactory": getattr(gf, "__version__", "version-unavailable"),
        },
        "inputs": {
            "source_constraints_sha256": sha256(args.source_constraints),
            "lowered_constraints_sha256": sha256(args.constraints),
            "profile_id": lowered["profile_id"],
            "profile_status": lowered["profile_status"],
        },
        "construction_parameters": {
            "waveguide_width_um": width,
            "waveguide_width_evidence": find_constraint(
                lowered, "waveguide_width"
            )["evidence"],
            "delta_length_um": delta_length,
            "length_y_um": length_y,
            "length_x_um": length_x,
            "scaffold_parameter_evidence": "ASSUMED",
            "backend": "gdsfactory_generic_pdk",
        },
        "geometry": {
            "bbox_width_um": float(component.dxsize),
            "bbox_height_um": float(component.dysize),
            "top_level_ports": sorted(component.ports.keys()),
            "reopened_ports": sorted(reopened.ports.keys()),
        },
        "checks": {
            "gds_nonempty": True,
            "gdsfactory_export_reopen": True,
            "nonempty_geometry": True,
            "ports_present_after_reopen": True,
            "minimum_bend_radius": "NOT_INDEPENDENTLY_CHECKED",
            "minimum_waveguide_spacing": "NOT_INDEPENDENTLY_CHECKED",
            "connectivity_equivalence": "NOT_YET_CHECKED",
            "independent_klayout_inspection": "DEFERRED_TO_NEXT_GATE",
            "optical_performance": "NOT_SIMULATED",
            "foundry_drc_lvs": "NOT_RUN",
        },
        "gds": {
            "path": gds_path.name,
            "size_bytes": gds_path.stat().st_size,
            "sha256": sha256(gds_path),
        },
        "resource_policy": lowered["resource_policy"],
    }
    manifest_path = args.output_dir / "candidate_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"GDSFACTORY_CANDIDATE_PASS: {gds_path}")
    print(f"CANDIDATE_MANIFEST: {manifest_path}")


if __name__ == "__main__":
    main()
