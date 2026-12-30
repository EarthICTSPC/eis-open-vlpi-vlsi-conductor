#!/usr/bin/env python3
"""Verify the repository-access conformance fixture against its SHA-256 manifest."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "fixtures/repository-access-conformance/manifest.json"


def main() -> int:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data.get("digest_algorithm") != "sha256":
        raise SystemExit("unsupported manifest digest algorithm")
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        raise SystemExit("manifest entries must be a non-empty list")

    seen = set()
    failures = []
    for entry in entries:
        rel = Path(entry["path"])
        if rel.is_absolute() or ".." in rel.parts:
            failures.append(f"unsafe path: {rel}")
            continue
        if str(rel) in seen:
            failures.append(f"duplicate path: {rel}")
            continue
        seen.add(str(rel))
        path = ROOT / rel
        if not path.is_file():
            failures.append(f"missing file: {rel}")
            continue
        content = path.read_bytes()
        observed = hashlib.sha256(content).hexdigest()
        if len(content) != entry["size_bytes"]:
            failures.append(f"size mismatch: {rel}")
        if observed != entry["sha256"]:
            failures.append(f"sha256 mismatch: {rel}")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print(f"PASS: verified {len(entries)} fixture files against SHA-256 manifest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
