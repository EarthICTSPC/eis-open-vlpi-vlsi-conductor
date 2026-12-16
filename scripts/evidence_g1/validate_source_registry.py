#!/usr/bin/env python3
"""Validate structural custody requirements for the EIS G1 source registry.

This validator checks completeness and internal consistency only. It does not
verify that source claims are accurate; human/source-document review remains
an explicit G1 acceptance requirement.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ALLOWED_STATUS = {
    "SOURCE_REPORTED", "REPRODUCED", "MEASURED",
    "SIMULATED", "INFERRED", "UNRESOLVED",
}
ALLOWED_VERIFICATION = {
    "PENDING_ORIGINAL_SOURCE_CHECK",
    "VERIFIED_AGAINST_ORIGINAL",
    "VERIFIED_AGAINST_ORIGINAL_WITH_BOUNDARY_QUALIFICATION",
    "PARTIAL_OFFICIAL_SUMMARY_VERIFIED",
}
SOURCE_FIELDS = {
    "source_id", "title", "authors", "publication_year",
    "source_type", "publisher", "url", "doi", "source_locator",
    "verification_state", "verification_notes", "source_copy_sha256",
    "source_copy_status", "source_copy_policy", "claims",
}
CLAIM_FIELDS = {
    "claim_id", "metric", "value", "uncertainty", "unit",
    "geography", "reference_year", "functional_unit", "boundary",
    "method", "provenance_status", "limitations", "source_locator",
}


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["registry root must be an object"]
    for field in ("schema_id", "schema_version", "as_of", "sources"):
        if field not in data:
            errors.append(f"missing registry field: {field}")
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        return errors + ["sources must be a non-empty array"]

    source_ids: set[str] = set()
    claim_ids: set[str] = set()
    for si, source in enumerate(sources):
        prefix = f"sources[{si}]"
        if not isinstance(source, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for field in sorted(SOURCE_FIELDS):
            if field not in source:
                errors.append(f"{prefix} missing {field}")
        sid = source.get("source_id")
        if isinstance(sid, str):
            if sid in source_ids:
                errors.append(f"duplicate source_id: {sid}")
            source_ids.add(sid)
        if source.get("verification_state") not in ALLOWED_VERIFICATION:
            errors.append(f"{prefix}.verification_state is invalid")
        for field in ("source_locator", "verification_notes", "source_copy_status", "source_copy_policy"):
            value = source.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")
        digest = source.get("source_copy_sha256")
        if digest is not None and (
            not isinstance(digest, str) or len(digest) != 64
            or any(ch not in "0123456789abcdef" for ch in digest)
        ):
            errors.append(f"{prefix}.source_copy_sha256 must be null or 64 lowercase hex characters")
        if not isinstance(source.get("publication_year"), int):
            errors.append(f"{prefix}.publication_year must be an integer")
        url = source.get("url")
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            errors.append(f"{prefix}.url must be an absolute HTTP(S) URL")
        claims = source.get("claims")
        if not isinstance(claims, list) or not claims:
            errors.append(f"{prefix}.claims must be a non-empty array")
            continue
        for ci, claim in enumerate(claims):
            cp = f"{prefix}.claims[{ci}]"
            if not isinstance(claim, dict):
                errors.append(f"{cp} must be an object")
                continue
            for field in sorted(CLAIM_FIELDS):
                if field not in claim:
                    errors.append(f"{cp} missing {field}")
            cid = claim.get("claim_id")
            if isinstance(cid, str):
                if cid in claim_ids:
                    errors.append(f"duplicate claim_id: {cid}")
                claim_ids.add(cid)
            if claim.get("provenance_status") not in ALLOWED_STATUS:
                errors.append(f"{cp}.provenance_status is not an allowed status")
            for field in (
                "metric", "unit", "geography", "functional_unit",
                "boundary", "method", "limitations", "source_locator",
            ):
                value = claim.get(field)
                if not isinstance(value, str) or not value.strip():
                    errors.append(f"{cp}.{field} must be a non-empty string")
            year = claim.get("reference_year")
            if year is not None and not isinstance(year, int):
                errors.append(f"{cp}.reference_year must be an integer or null")
            if year is None and not str(claim.get("reference_year_note", "")).strip():
                errors.append(f"{cp}.reference_year_note required when reference_year is null")
            if "value" not in claim:
                errors.append(f"{cp} missing value")
    return errors


def main() -> int:
    default = Path(__file__).resolve().parents[2] / "research/evidence/EIS-G1-SOURCE-REGISTRY-001.json"
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot read valid JSON from {path}: {exc}")
        return 2
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    source_count = len(data["sources"])
    claim_count = sum(len(source["claims"]) for source in data["sources"])
    partial = sum(source["verification_state"].startswith("PARTIAL") for source in data["sources"])
    print(f"PASS: {source_count} sources, {claim_count} claims; structural validation only")
    print(f"INFO: {partial} source(s) remain partially verified")
    print("NOTE: source-byte hashes and G1 artifact custody remain separately gated")
    return 0


if __await__:
    pass
