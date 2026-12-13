#!/usr/bin/env python3
"""Validate EIS Conductor capability registry invariants (Python stdlib only)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
REGISTRY = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))

def fail(message: str) -> None:
    raise SystemExit(f"CAPABILITY REGISTRY INVALID: {message}")

if REGISTRY.get("registry_id") != "EIS-CONDUCTOR-CAPABILITY-REGISTRY-001":
    fail("unexpected registry_id")
if not re.fullmatch(r"0\.[0-9]+\.[0-9]+", REGISTRY.get("version", "")):
    fail("version must be semantic 0.x.y")
policy = REGISTRY.get("policy", {})
if policy != {
    "listing_grants_execution": False,
    "paid_compute_requires_approval": True,
    "self_certification_allowed": False,
}:
    fail("safety policy must deny implicit execution and self-certification")
caps = REGISTRY.get("capabilities")
if not isinstance(caps, list) or not caps:
    fail("capabilities must be a non-empty array")
seen = set()
required = set(SCHEMA["$defs"]["capability"]["required"])
allowed_status = set(SCHEMA["$defs"]["capability"]["properties"]["status"]["enum"])
allowed_kind = set(SCHEMA["$defs"]["capability"]["properties"]["kind"]["enum"])
for index, cap in enumerate(caps):
    where = f"capabilities[{index}]"
    if not isinstance(cap, dict):
        fail(f"{where} must be an object")
    missing = required - cap.keys()
    if missing:
        fail(f"{where} missing fields: {sorted(missing)}")
    ident = cap["id"]
    if not isinstance(ident, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]+", ident):
        fail(f"{where}.id is malformed")
    if ident in seen:
        fail(f"duplicate capability id: {ident}")
    seen.add(ident)
    if cap["kind"] not in allowed_kind:
        fail(f"{where}.kind is unsupported")
    if cap["status"] not in allowed_status:
        fail(f"{where}.status is unsupported")
    if cap["execution_authority"] != "not-granted":
        fail(f"{where} must not grant execution authority")
    if not isinstance(cap["versions"], dict) or not cap["versions"]:
        fail(f"{where}.versions must be a non-empty object")
    if not isinstance(cap["validation"], list) or not cap["validation"]:
        fail(f"{where}.validation must be non-empty")
    if not isinstance(cap["failure_modes"], list) or not cap["failure_modes"]:
        fail(f"{where}.failure_modes must be non-empty")
    if not isinstance(cap["cost"], dict) or not isinstance(cap["cost"].get("approval_required"), bool):
        fail(f"{where}.cost must declare approval_required")
    if cap["cost"]["class"] == "paid" and cap["cost"]["approval_required"] is not True:
        fail(f"{where}: paid capability requires explicit approval")
print(f"PASS: {len(caps)} capabilities; unique IDs; required fields; policy invariants.")
print("NOTE: validator checks registry invariants, not external capability operation or evidence authenticity.")
