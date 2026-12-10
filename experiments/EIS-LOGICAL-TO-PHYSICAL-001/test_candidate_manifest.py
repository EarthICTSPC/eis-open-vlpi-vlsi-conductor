"""Small acceptance checks for the generated candidate evidence manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    manifest = json.loads((BUILD / "candidate_manifest.json").read_text())
    gds = BUILD / manifest["gds"]["path"]
    assert manifest["status"] == "GDS_EXPORTED_AND_GDSFACTORY_ROUNDTRIP_PASSED"
    assert gds.is_file() and gds.stat().st_size > 0
    assert digest(gds) == manifest["gds"]["sha256"]
    assert manifest["construction_parameters"]["waveguide_width_evidence"] == "ASSUMED"
    assert manifest["checks"]["minimum_bend_radius"] == "NOT_INDEPENDENTLY_CHECKED"
    assert manifest["checks"]["minimum_waveguide_spacing"] == "NOT_INDEPENDENTLY_CHECKED"
    assert manifest["checks"]["independent_klayout_inspection"] == "DEFERRED_TO_NEXT_GATE"
    assert manifest["resource_policy"]["flexcredits_budget"] == 0
    print("CANDIDATE_MANIFEST_TESTS_PASS")


if __name__ == "__main__":
    main()
