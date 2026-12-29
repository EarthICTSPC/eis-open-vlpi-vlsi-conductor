#!/usr/bin/env python3
"""Validate the EIS Tian PTC reconstruction manifest and fail closed."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker


SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schemas" / "eis.tian.ptc.reconstruction_manifest.schema.json"
DEFAULT_MANIFEST = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "02-architecture"
    / "EIS-TIAN-PTC-RECONSTRUCTION-MANIFEST-001.yaml"
)


def load_yaml(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def validate_manifest(manifest, schema):
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(manifest),
        key=lambda error: (list(error.absolute_path), error.message),
    )
    if errors:
        details = []
        for error in errors:
            location = "$" + "".join(
                f"[{part}]" if isinstance(part, int) else f".{part}"
                for part in error.absolute_path
            )
            details.append(f"{location}: {error.message}")
        raise ValueError("\n".join(details))

    # Cross-field consistency: a source cannot claim retained bytes without a digest.
    for name in ("primary_article", "supporting_information"):
        source = manifest["sources"][name]
        if source["local_bytes_in_inspected_pcell_branch"] and source["sha256"] is None:
            raise ValueError(f"sources.{name}: local bytes are true but sha256 is null")

    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", nargs="?", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--schema", type=Path, default=SCHEMA_PATH)
    args = parser.parse_args()

    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        manifest = load_yaml(args.manifest)
        validate_manifest(manifest, schema)
    except Exception as exc:  # fail closed, including parse and I/O errors
        print(f"MANIFEST_INVALID: {exc}", file=sys.stderr)
        return 1

    print(f"MANIFEST_VALID: {args.manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
