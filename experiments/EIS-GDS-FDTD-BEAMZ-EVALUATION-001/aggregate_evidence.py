from __future__ import annotations

import hashlib
import json
from pathlib import Path

from gds_fdtd.smatrix import SMatrix

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
EXPECTED_MESHES = (6, 8, 10)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    records = []
    for mesh in EXPECTED_MESHES:
        record_path = EVIDENCE / f"mesh_{mesh}" / f"mesh_{mesh}.json"
        smatrix_path = EVIDENCE / f"mesh_{mesh}" / f"beamz_mesh_{mesh}.npz"
        if not record_path.is_file() or not smatrix_path.is_file():
            raise FileNotFoundError(f"Missing evidence for mesh {mesh}")
        record = json.loads(record_path.read_text())
        if record.get("status") != "MESH_RUN_COMPLETED":
            raise RuntimeError(f"Mesh {mesh} did not complete")
        if record.get("smatrix_roundtrip_verified") is not True:
            raise RuntimeError(f"Mesh {mesh} did not verify S-matrix round-trip")
        actual_hash = sha256(smatrix_path)
        if actual_hash != record.get("smatrix_sha256"):
            raise RuntimeError(f"S-matrix SHA-256 mismatch for mesh {mesh}")
        reopened = SMatrix.from_npz(str(smatrix_path))
        if list(reopened.port_names) != list(record["port_names"]):
            raise RuntimeError(f"Reopened S-matrix port mismatch for mesh {mesh}")
        record["aggregate_reopen_verified"] = True
        records.append(record)

    input_hashes = records[0]["input_hashes"]
    if any(record["input_hashes"] != input_hashes for record in records[1:]):
        raise RuntimeError("Input hashes differ across mesh jobs")

    for previous, current in zip(records, records[1:]):
        current["successive_S21_delta_db"] = abs(
            current["S21_magnitude_db"] - previous["S21_magnitude_db"]
        )
        current["compared_to_mesh_setting"] = previous["mesh_setting"]

    accounting = [record["resource_accounting"] for record in records]
    if any(item["flexcredits"] != 0 or item["cloud_submissions"] != 0 for item in accounting):
        raise RuntimeError("Non-zero cloud or FlexCredit accounting detected")
    if any(item["execution"] != "local CPU" for item in accounting):
        raise RuntimeError("Unexpected non-local solver execution detected")

    summary = {
        "schema": "eis.photonic.beamz-evaluation-results.v2",
        "experiment": "EIS-GDS-FDTD-BEAMZ-EVALUATION-001",
        "status": "ALL_MESHES_COMPLETED_AND_VERIFIED",
        "expected_mesh_settings": list(EXPECTED_MESHES),
        "input_hashes": input_hashes,
        "results": records,
        "resource_accounting": {
            "engine": "BeamZ",
            "execution": "local CPU",
            "flexcredits": 0,
            "cloud_submissions": 0,
            "commercial_license": False,
        },
        "interpretation": (
            "Mesh changes are numerical evidence only. No qualification threshold, "
            "foundry model, or cross-solver equivalence is asserted."
        ),
    }
    summary_path = EVIDENCE / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
