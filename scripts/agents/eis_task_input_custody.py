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


def _safe_local_file(root: Path, uri: str) -> Path | None:
    candidate_text = Path(uri)
    if candidate_text.is_absolute() or any(part in ("..", "") for part in candidate_text.parts):
        return None
    root_resolved = root.resolve()
    candidate = root / candidate_text
    # Reject symlinks in every path component, including the final file.
    current = root
    for part in candidate_text.parts:
        current = current / part
        if current.is_symlink():
            return None
    resolved = candidate.resolve()
    if root_resolved not in resolved.parents or not resolved.is_file():
        return None
    return resolved


def evaluate_task_input_custody(
    task: dict[str, Any], result: dict[str, Any], artifact_root: str | Path
) -> tuple[str, str]:
    """Return (ACCEPT|INCONCLUSIVE|REJECT, reason) for declared KKA inputs."""
    context = task.get("domain_context", {}).get("input_custody")
    if context is None:
        return "INCONCLUSIVE", "KKA Task has no input_custody declaration"
    if not isinstance(context, dict):
        return "REJECT", "Task domain_context.input_custody must be an object"

    manifest_role = context.get("manifest_role")
    required_ids = context.get("required_artifact_ids")
    if manifest_role != "custody_manifest" or set(required_ids or []) != REQUIRED_KKA_CUSTODY_IDS:
        return "REJECT", "KKA custody declaration must pin the manifest and all three released assets"

    task_inputs = task.get("inputs", [])
    by_role = {}
    for item in task_inputs:
        role = item.get("role")
        if role in by_role:
            return "REJECT", f"duplicate Task input role: {role}"
        by_role[role] = item

    manifest_ref = by_role.get(manifest_role)
    if not manifest_ref:
        return "INCONCLUSIVE", "hash-pinned custody manifest Task input is missing"
    manifest_digest = manifest_ref.get("sha256")
    if not isinstance(manifest_digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", manifest_digest):
        return "INCONCLUSIVE", "custody manifest SHA-256 is not pinned"

    root = Path(artifact_root)
    manifest_path = _safe_local_file(root, manifest_ref.get("uri", ""))
    if manifest_path is None:
        return "REJECT", "custody manifest path is absolute, escaping, symlinked, or missing"
    actual_manifest_digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    if actual_manifest_digest.lower() != manifest_digest.lower():
        return "REJECT", "custody manifest bytes do not match the Task SHA-256"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return "REJECT", "custody manifest is unreadable JSON"

    manifest_items = manifest.get("artifacts")
    if not isinstance(manifest_items, list):
        return "REJECT", "custody manifest artifacts must be an array"
    manifest_by_id = {}
    for item in manifest_items:
        artifact_id = item.get("artifact_id") if isinstance(item, dict) else None
        if not artifact_id or artifact_id in manifest_by_id:
            return "REJECT", "custody manifest has a missing or duplicate artifact_id"
        manifest_by_id[artifact_id] = item

    for artifact_id in sorted(REQUIRED_KKA_CUSTODY_IDS):
        role = f"custody:{artifact_id}"
        task_ref = by_role.get(role)
        manifest_item = manifest_by_id.get(artifact_id)
        if not task_ref or not manifest_item:
            return "INCONCLUSIVE", f"Task or manifest is missing {artifact_id}"
        expected_hash = manifest_item.get("sha256")
        if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
            return "INCONCLUSIVE", f"{artifact_id} SHA-256 is not pinned in the reviewed manifest"
        if not isinstance(task_ref.get("sha256"), str) or task_ref["sha256"].lower() != expected_hash.lower():
            return "REJECT", f"Task {role} digest differs from the custody manifest"
        if task_ref.get("uri") != manifest_item.get("filename"):
            return "REJECT", f"Task {role} path does not name the manifest filename"
        if task_ref.get("expected_size_bytes") not in (None, manifest_item.get("expected_size_bytes")):
            return "REJECT", f"Task {role} expected byte size differs from the manifest"
        if _safe_local_file(root, task_ref.get("uri", "")) is None:
            return "INCONCLUSIVE", f"staged {artifact_id} file is missing or not path-safe"

    # Import the existing PR #125 verifier at runtime. The stacked PR depends on
    # that verifier being present; no second SHA-256 implementation is maintained.
    try:
        from scripts.video_g1.verify_reds4_artifact_custody import verify
    except ImportError:
        return "INCONCLUSIVE", "PR #125 custody verifier is not present on this Conductor base"
    rows, complete = verify(manifest, root)
    if not complete:
        statuses = ", ".join(f"{row.get('artifact_id')}={row.get('status')}" for row in rows)
        return "INCONCLUSIVE", "PR #125 byte verifier did not pass: " + statuses

    observed = {row.get("artifact_id"): row.get("observed_sha256", "").lower() for row in rows}
    declared_hashes = {
        item.get("sha256", "").lower()
        for item in task_inputs
        if isinstance(item.get("sha256"), str)
    }
    provenance_hashes = {
        item.lower() for item in result.get("provenance", {}).get("input_hashes", [])
        if isinstance(item, str)
    }
    if manifest_digest.lower() not in provenance_hashes:
        return "INCONCLUSIVE", "custody manifest digest is not bound to Result provenance"
    for artifact_id in REQUIRED_KKA_CUSTODY_IDS:
        digest = observed.get(artifact_id, "")
        if not digest or digest not in declared_hashes or digest not in provenance_hashes:
            return "INCONCLUSIVE", f"{artifact_id} verified bytes are not bound to Task and Result provenance"

    return "ACCEPT", "PR #125 verified every staged release asset and all observed digests match Task and Result provenance"
