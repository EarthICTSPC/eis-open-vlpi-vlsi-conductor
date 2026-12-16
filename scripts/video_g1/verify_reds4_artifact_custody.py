#!/usr/bin/env python3
"""Check locally staged REDS4/VRT artifact custody without downloading anything.

Exit codes:
  0: all artifacts match byte-size and pinned SHA-256; license gate is cleared
  2: missing artifact, size/hash mismatch, or SHA-256 not yet pinned
  3: artifacts verified but commercial-use rights gate remains blocked
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(manifest: dict, artifact_dir: Path) -> tuple[list[dict], bool]:
    results = []
    complete = True
    for artifact in manifest["artifacts"]:
        path = artifact_dir / artifact["filename"]
        item = {
            "artifact_id": artifact["artifact_id"],
            "path": str(path),
            "exists": path.is_file(),
            "expected_size_bytes": artifact["expected_size_bytes"],
            "expected_sha256": artifact.get("sha256"),
            "observed_size_bytes": None,
            "observed_sha256": None,
            "status": "MISSING",
        }
        if path.is_file():
            item["observed_size_bytes"] = path.stat().st_size
            item["observed_sha256"] = sha256_file(path)
            if item["observed_size_bytes"] != artifact["expected_size_bytes"]:
                item["status"] = "SIZE_MISMATCH"
                complete = False
            elif not item["expected_sha256"]:
                item["status"] = "HASH_NOT_PINNED"
                complete = False
            elif item["observed_sha256"] != item["expected_sha256"]:
                item["status"] = "HASH_MISMATCH"
                complete = False
            else:
                item["status"] = "VERIFIED"
        else:
            complete = False
        results.append(item)
    return results, complete


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    args = parser.parse_args()

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "INVALID_MANIFEST", "error": str(exc)}))
        return 2

    results, complete = verify(manifest, args.artifact_dir)
    rights_gate = manifest.get("source_code", {}).get("commercial_use_gate", "UNSPECIFIED")
    rights_cleared = rights_gate == "CLEARED"
    report = {
        "schema_id": "EIS-REDS4-VRT-ARTIFACT-CHECK-001",
        "status": "ARTIFACTS_VERIFIED" if complete else "CUSTODY_INCOMPLETE",
        "rights_gate": rights_gate,
        "artifacts": results,
    }
    if complete and not rights_cleared:
        report["status"] = "ARTIFACTS_VERIFIED_BUT_USE_BLOCKED"
    print(json.dumps(report, indent=2))
    if not complete:
        return 2
    if not rights_cleared:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
