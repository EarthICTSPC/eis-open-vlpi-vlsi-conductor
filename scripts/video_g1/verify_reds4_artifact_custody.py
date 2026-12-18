#!/usr/bin/env python3
"""Check locally staged REDS4/VRT artifact custody without downloading anything.

Exit codes:
  0: all artifacts match byte-size and pinned SHA-256; license gate is cleared
  2: missing, unsafe, malformed, or mismatched artifact/manifest
  3: artifacts verified but commercial-use rights gate remains blocked
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


_SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_artifact_path(artifact_dir: Path, filename: Any) -> tuple[str, Path | None]:
    if not isinstance(filename, str) or not filename:
        return "PATH_UNSAFE", None
    relative = Path(filename)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        return "PATH_UNSAFE", None
    root = artifact_dir.resolve()
    current = artifact_dir
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            return "PATH_UNSAFE", None
    candidate = artifact_dir / relative
    resolved = candidate.resolve()
    if root not in resolved.parents:
        return "PATH_UNSAFE", None
    if not resolved.exists():
        return "MISSING", None
    if not resolved.is_file():
        return "PATH_UNSAFE", None
    return "PRESENT", resolved


def verify(manifest: dict, artifact_dir: Path) -> tuple[list[dict], bool]:
    if not isinstance(manifest, dict) or not isinstance(manifest.get("artifacts"), list):
        raise ValueError("manifest must be an object with an artifacts array")

    results = []
    complete = True
    seen_ids = set()
    for artifact in manifest["artifacts"]:
        if not isinstance(artifact, dict):
            raise ValueError("each manifest artifact must be an object")
        artifact_id = artifact.get("artifact_id")
        if not isinstance(artifact_id, str) or not artifact_id or artifact_id in seen_ids:
            raise ValueError("artifact_id must be a unique non-empty string")
        seen_ids.add(artifact_id)
        filename = artifact.get("filename")
        expected_size = artifact.get("expected_size_bytes")
        if isinstance(expected_size, bool) or not isinstance(expected_size, int) or expected_size < 0:
            raise ValueError(f"{artifact_id}: expected_size_bytes must be a non-negative integer")
        expected_hash = artifact.get("sha256")
        if expected_hash not in (None, "") and (
            not isinstance(expected_hash, str) or not _SHA256.fullmatch(expected_hash)
        ):
            raise ValueError(f"{artifact_id}: sha256 must be null or 64 hexadecimal characters")

        path_status, path = _safe_artifact_path(artifact_dir, filename)
        item = {
            "artifact_id": artifact_id,
            "path": str(artifact_dir / filename) if isinstance(filename, str) else None,
            "exists": path_status == "PRESENT",
            "expected_size_bytes": expected_size,
            "expected_sha256": expected_hash,
            "observed_size_bytes": None,
            "observed_sha256": None,
            "status": path_status,
        }
        if path_status == "MISSING":
            complete = False
        elif path_status == "PATH_UNSAFE":
            complete = False
        else:
            item["observed_size_bytes"] = path.stat().st_size
            if item["observed_size_bytes"] != expected_size:
                item["status"] = "SIZE_MISMATCH"
                complete = False
            elif not expected_hash:
                item["status"] = "HASH_NOT_PINNED"
                complete = False
            else:
                item["observed_sha256"] = sha256_file(path)
                if item["observed_sha256"] != expected_hash.lower():
                    item["status"] = "HASH_MISMATCH"
                    complete = False
                else:
                    item["status"] = "VERIFIED"
        results.append(item)
    return results, complete


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    args = parser.parse_args()

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        results, complete = verify(manifest, args.artifact_dir)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "INVALID_MANIFEST", "error": str(exc)}))
        return 2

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
