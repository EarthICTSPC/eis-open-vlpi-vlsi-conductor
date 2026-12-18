"""Bind canonical KKA Task inputs to the PR #125 local custody verifier.

The verifier remains the single byte-integrity implementation. This adapter
adds Task-role/manifest binding and makes its result a prerequisite for KKA
G1/G2 acceptance. It performs no acquisition or network access.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


REQUIRED_KKA_CUSTODY_IDS = {
    "REDS4_ARCHIVE",
    "VRT_001_CHECKPOINT",
    "SPYNET_AUX_CHECKPOINT",
}
_SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")
CUSTODY_RECEIPT_SCHEMA_VERSION = "EIS-KKA-CUSTODY-RECEIPTS-1.0"
CUSTODY_VERIFIER_ID = "scripts.video_g1.verify_reds4_artifact_custody.verify"
CUSTODY_VERIFIER_VERSION = "4c03b9ec310b0e506836a5404643c4a0899b9934"


def _local_file(root: Path, uri: Any) -> tuple[str, Path | None]:
    """Return ACCEPT/path, INCONCLUSIVE/missing, or REJECT/unsafe."""
    if not isinstance(uri, str) or not uri:
        return "REJECT", None
    relative = Path(uri)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        return "REJECT", None
    root_resolved = root.resolve()
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            return "REJECT", None
    candidate = root / relative
    resolved = candidate.resolve()
    if root_resolved not in resolved.parents:
        return "REJECT", None
    if not resolved.exists():
        return "INCONCLUSIVE", None
    if not resolved.is_file():
        return "REJECT", None
    return "ACCEPT", resolved


def _pinned_digest(value: Any, label: str) -> tuple[str, str]:
    if value is None or value == "":
        return "INCONCLUSIVE", f"{label} SHA-256 is not pinned"
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        return "REJECT", f"{label} SHA-256 is malformed"
    return "ACCEPT", value.lower()


def evaluate_task_input_custody(
    task: dict[str, Any], result: dict[str, Any], artifact_root: str | Path
) -> tuple[str, str]:
    """Return (ACCEPT|INCONCLUSIVE|REJECT, reason) for declared KKA inputs."""
    domain_context = task.get("domain_context")
    if not isinstance(domain_context, dict):
        return "REJECT", "KKA Task domain_context must be an object"
    context = domain_context.get("input_custody")
    if context is None:
        return "INCONCLUSIVE", "KKA Task has no input_custody declaration"
    if not isinstance(context, dict):
        return "REJECT", "Task domain_context.input_custody must be an object"

    manifest_role = context.get("manifest_role")
    required_ids = context.get("required_artifact_ids")
    if (
        manifest_role != "custody_manifest"
        or not isinstance(required_ids, list)
        or len(required_ids) != len(REQUIRED_KKA_CUSTODY_IDS)
        or set(required_ids) != REQUIRED_KKA_CUSTODY_IDS
    ):
        return "REJECT", "KKA custody declaration must pin the manifest and all three released assets"

    task_inputs = task.get("inputs")
    if not isinstance(task_inputs, list):
        return "REJECT", "Task inputs must be an array"
    # Workloads may legitimately contain repeated semantic roles (for example,
    # six REDS4 frames all use reds4_input_frame). Only custody bindings must be
    # unique because each one identifies a single manifest artifact.
    unique_custody_roles = {
        manifest_role,
        *(f"custody:{artifact_id}" for artifact_id in REQUIRED_KKA_CUSTODY_IDS),
    }
    by_role = {}
    for item in task_inputs:
        if not isinstance(item, dict):
            return "REJECT", "Task input entry must be an object"
        role = item.get("role")
        if not isinstance(role, str) or not role:
            return "REJECT", "Task input role is missing or malformed"
        if role in unique_custody_roles:
            if role in by_role:
                return "REJECT", f"duplicate custody Task input role: {role}"
            by_role[role] = item

    manifest_ref = by_role.get(manifest_role)
    if not manifest_ref:
        return "INCONCLUSIVE", "custody manifest Task input is missing"
    digest_status, manifest_digest = _pinned_digest(manifest_ref.get("sha256"), "custody manifest")
    if digest_status != "ACCEPT":
        return digest_status, manifest_digest

    root = Path(artifact_root)
    path_status, manifest_path = _local_file(root, manifest_ref.get("uri"))
    if path_status != "ACCEPT":
        if path_status == "INCONCLUSIVE":
            return path_status, "staged custody manifest bytes are missing"
        return "REJECT", "custody manifest path is absolute, escaping, symlinked, or malformed"
    try:
        manifest_bytes = manifest_path.read_bytes()
        actual_manifest_digest = hashlib.sha256(manifest_bytes).hexdigest()
        if actual_manifest_digest.lower() != manifest_digest:
            return "REJECT", "custody manifest bytes do not match the Task SHA-256"
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return "REJECT", "custody manifest is unreadable UTF-8 JSON"

    if not isinstance(manifest, dict):
        return "REJECT", "custody manifest root must be an object"
    manifest_items = manifest.get("artifacts")
    if not isinstance(manifest_items, list):
        return "REJECT", "custody manifest artifacts must be an array"
    manifest_by_id = {}
    for item in manifest_items:
        if not isinstance(item, dict):
            return "REJECT", "custody manifest artifact entry must be an object"
        artifact_id = item.get("artifact_id")
        if not isinstance(artifact_id, str) or not artifact_id or artifact_id in manifest_by_id:
            return "REJECT", "custody manifest has a missing or duplicate artifact_id"
        manifest_by_id[artifact_id] = item

    if set(manifest_by_id) != REQUIRED_KKA_CUSTODY_IDS:
        return "REJECT", "custody manifest artifact IDs must exactly match the three required release assets"

    task_refs_by_id = {}
    for artifact_id in sorted(REQUIRED_KKA_CUSTODY_IDS):
        role = f"custody:{artifact_id}"
        task_ref = by_role.get(role)
        manifest_item = manifest_by_id.get(artifact_id)
        if not task_ref or not manifest_item:
            return "INCONCLUSIVE", f"Task or manifest is missing {artifact_id}"

        expected_hash_status, expected_hash = _pinned_digest(
            manifest_item.get("sha256"), f"{artifact_id} manifest"
        )
        if expected_hash_status != "ACCEPT":
            return expected_hash_status, expected_hash
        task_hash_status, task_hash = _pinned_digest(
            task_ref.get("sha256"), f"{artifact_id} Task input"
        )
        if task_hash_status != "ACCEPT":
            return task_hash_status, task_hash
        if task_hash != expected_hash:
            return "REJECT", f"Task {role} digest differs from the custody manifest"

        filename = manifest_item.get("filename")
        if not isinstance(filename, str) or not filename:
            return "REJECT", f"{artifact_id} manifest filename is malformed"
        if task_ref.get("uri") != filename:
            return "REJECT", f"Task {role} path does not exactly match the manifest filename"
        expected_size = manifest_item.get("expected_size_bytes")
        if isinstance(expected_size, bool) or not isinstance(expected_size, int) or expected_size < 0:
            return "REJECT", f"{artifact_id} manifest expected_size_bytes is malformed"
        if task_ref.get("expected_size_bytes") not in (None, expected_size):
            return "REJECT", f"Task {role} expected byte size differs from the manifest"

        path_status, staged_path = _local_file(root, filename)
        if path_status == "INCONCLUSIVE":
            return "INCONCLUSIVE", f"staged {artifact_id} file is missing"
        if path_status == "REJECT":
            return "REJECT", f"staged {artifact_id} path is unsafe or malformed"
        task_refs_by_id[artifact_id] = (task_ref, staged_path, expected_hash, expected_size)

    # Import the existing PR #125 verifier at runtime. The stacked PR depends on
    # that verifier being present; no second byte-hashing verifier is maintained.
    try:
        from scripts.video_g1.verify_reds4_artifact_custody import verify
    except ImportError:
        return "INCONCLUSIVE", "PR #125 custody verifier is not present on this Conductor base"

    try:
        rows, complete = verify(manifest, root)
    except (KeyError, TypeError, ValueError, OSError):
        return "REJECT", "PR #125 verifier rejected the custody manifest structure"
    except Exception as exc:
        # A verifier crash is unavailable evidence, not proof of malicious bytes.
        return "INCONCLUSIVE", f"PR #125 verifier execution failed: {type(exc).__name__}"
    if not isinstance(rows, list) or not isinstance(complete, bool):
        return "REJECT", "PR #125 verifier returned malformed rows or completion status"
    rows_by_id = {}
    for row in rows:
        if not isinstance(row, dict):
            return "REJECT", "PR #125 verifier returned a malformed artifact row"
        artifact_id = row.get("artifact_id")
        if not isinstance(artifact_id, str) or artifact_id in rows_by_id:
            return "REJECT", "PR #125 verifier returned a missing or duplicate artifact_id"
        rows_by_id[artifact_id] = row

    for artifact_id, (task_ref, staged_path, expected_hash, expected_size) in task_refs_by_id.items():
        row = rows_by_id.get(artifact_id)
        if row is None:
            return "INCONCLUSIVE", f"PR #125 verifier did not return {artifact_id}"
        status = row.get("status")
        if status in ("HASH_MISMATCH", "SIZE_MISMATCH", "PATH_UNSAFE"):
            return "REJECT", f"{artifact_id} byte verification failed: {status}"
        if status in ("MISSING", "HASH_NOT_PINNED"):
            return "INCONCLUSIVE", f"{artifact_id} byte verification incomplete: {status}"
        if status != "VERIFIED":
            return "INCONCLUSIVE", f"{artifact_id} byte verification state is unknown: {status}"
        observed_hash = row.get("observed_sha256")
        observed_size = row.get("observed_size_bytes")
        if not isinstance(observed_hash, str) or not _SHA256.fullmatch(observed_hash):
            return "REJECT", f"{artifact_id} verifier observed digest is malformed"
        if observed_hash.lower() != expected_hash:
            return "REJECT", f"{artifact_id} observed digest differs from the pinned digest"
        if observed_size != expected_size:
            return "REJECT", f"{artifact_id} observed size differs from the pinned size"
        if row.get("path") != str(root / task_ref["uri"]):
            return "REJECT", f"{artifact_id} verifier path does not match the Task input path"

    if not complete:
        return "INCONCLUSIVE", "PR #125 verifier did not report complete custody verification"

    provenance = result.get("provenance")
    if not isinstance(provenance, dict):
        return "INCONCLUSIVE", "Result provenance is missing"
    input_hashes = provenance.get("input_hashes")
    if not isinstance(input_hashes, list):
        return "INCONCLUSIVE", "Result provenance input_hashes is missing"
    provenance_hashes = {item.lower() for item in input_hashes if isinstance(item, str)}
    if manifest_digest not in provenance_hashes:
        return "INCONCLUSIVE", "custody manifest digest is not bound to Result provenance"
    for artifact_id, (_, _, expected_hash, _) in task_refs_by_id.items():
        if expected_hash not in provenance_hashes:
            return "INCONCLUSIVE", f"{artifact_id} verified digest is not bound to Result provenance"

    receipts = []
    for artifact_id, (task_ref, _, expected_hash, expected_size) in sorted(task_refs_by_id.items()):
        row = rows_by_id[artifact_id]
        receipts.append({
            "role": f"custody:{artifact_id}",
            "artifact_id": artifact_id,
            "path": task_ref["uri"],
            "expected_hash": expected_hash,
            "observed_hash": row["observed_sha256"].lower(),
            "expected_size": expected_size,
            "observed_size": row["observed_size_bytes"],
            "manifest_digest": manifest_digest,
            "verifier_id": CUSTODY_VERIFIER_ID,
            "verifier_version": CUSTODY_VERIFIER_VERSION,
            "outcome": "VERIFIED",
        })
    provenance["custody_receipt_schema_version"] = CUSTODY_RECEIPT_SCHEMA_VERSION
    provenance["custody_receipts"] = receipts

    receipt_decision, receipt_reason = validate_custody_receipts(task, result)
    if receipt_decision != "ACCEPT":
        return receipt_decision, receipt_reason

    return "ACCEPT", "PR #125 verified every staged release asset and structured per-role custody receipts match the Task and Result provenance"


def validate_custody_receipts(
    task: dict[str, Any], result: dict[str, Any]
) -> tuple[str, str]:
    """Validate the canonical per-role receipt set at the acceptance boundary."""
    provenance = result.get("provenance")
    if not isinstance(provenance, dict):
        return "INCONCLUSIVE", "Result provenance is missing for custody receipts"
    if provenance.get("custody_receipt_schema_version") != CUSTODY_RECEIPT_SCHEMA_VERSION:
        return "INCONCLUSIVE", "custody receipt schema version is missing or unsupported"
    receipts = provenance.get("custody_receipts")
    if not isinstance(receipts, list):
        return "INCONCLUSIVE", "structured custody receipts are missing"
    if len(receipts) != len(REQUIRED_KKA_CUSTODY_IDS):
        return "REJECT", "custody receipt set must contain exactly three required artifact roles"

    task_by_role = {}
    for item in task.get("inputs", []):
        if isinstance(item, dict) and item.get("role", "").startswith("custody:"):
            role = item["role"]
            if role in task_by_role:
                return "REJECT", f"duplicate Task custody role: {role}"
            task_by_role[role] = item
    manifest_inputs = [
        item for item in task.get("inputs", [])
        if isinstance(item, dict) and item.get("role") == "custody_manifest"
    ]
    if len(manifest_inputs) != 1:
        return "REJECT", "Task must contain exactly one custody manifest input"
    manifest_digest_status, manifest_digest = _pinned_digest(
        manifest_inputs[0].get("sha256"), "custody manifest"
    )
    if manifest_digest_status != "ACCEPT":
        return manifest_digest_status, manifest_digest

    by_artifact = {}
    for receipt in receipts:
        if not isinstance(receipt, dict):
            return "REJECT", "custody receipt entry must be an object"
        artifact_id = receipt.get("artifact_id")
        if not isinstance(artifact_id, str) or artifact_id in by_artifact:
            return "REJECT", "custody receipts contain a missing or duplicate artifact_id"
        by_artifact[artifact_id] = receipt
    if set(by_artifact) != REQUIRED_KKA_CUSTODY_IDS:
        return "REJECT", "custody receipts must exactly cover the three required artifact IDs"

    for artifact_id, receipt in by_artifact.items():
        role = f"custody:{artifact_id}"
        task_ref = task_by_role.get(role)
        if not isinstance(task_ref, dict):
            return "INCONCLUSIVE", f"Task input for receipt role {role} is missing"
        expected_hash = task_ref.get("sha256")
        if not isinstance(expected_hash, str) or not _SHA256.fullmatch(expected_hash):
            return "INCONCLUSIVE", f"Task input digest for {role} is not pinned"
        expected_size = receipt.get("expected_size")
        observed_size = receipt.get("observed_size")
        if (
            isinstance(expected_size, bool)
            or not isinstance(expected_size, int)
            or expected_size < 0
            or observed_size != expected_size
            or task_ref.get("expected_size_bytes") not in (None, expected_size)
        ):
            return "REJECT", f"custody receipt size for {artifact_id} does not match the manifest and Task"
        required = {
            "role": role,
            "artifact_id": artifact_id,
            "path": task_ref.get("uri"),
            "expected_hash": expected_hash.lower(),
            "observed_hash": expected_hash.lower(),
            "expected_size": expected_size,
            "observed_size": observed_size,
            "manifest_digest": manifest_digest,
            "verifier_id": CUSTODY_VERIFIER_ID,
            "verifier_version": CUSTODY_VERIFIER_VERSION,
            "outcome": "VERIFIED",
        }
        if receipt != required:
            return "REJECT", f"custody receipt for {artifact_id} does not match the Task, manifest, verifier, or verified outcome"
    return "ACCEPT", "all three structured custody receipts are complete and bound to Task inputs and the manifest"
