#!/usr/bin/env python3
"""Emit reproducible hashes for the paired EIS reviewer packet artifacts."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "docs/learning/agentized/repository-access"
ARTIFACTS = {
    "condition_a_preamble": BASE / "reviewer-prompt-no-tools.md",
    "condition_b_preamble": BASE / "reviewer-prompt-authorized-tools.md",
    "common_task": BASE / "reviewer-task-common.md",
    "run_protocol": BASE / "reviewer-run-protocol.md",
    "protocol_clarification": BASE / "reviewer-run-protocol-clarification-0.2.md",
    "evidence_schema": BASE / "reviewer-evidence.schema.json",
    "evidence_template": BASE / "reviewer-evidence-template.json",
    "fixture_manifest": ROOT / "fixtures/repository-access-conformance/manifest.json",
}
HANDOFF = "Now append and perform the **Common reviewer task** in `reviewer-task-common.md` exactly as written. Do not change its requirements."

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main() -> int:
    missing = [str(path.relative_to(ROOT)) for path in ARTIFACTS.values() if not path.is_file()]
    if missing:
        raise SystemExit("missing packet artifacts: " + ", ".join(missing))
    a = ARTIFACTS["condition_a_preamble"].read_text(encoding="utf-8").rstrip()
    b = ARTIFACTS["condition_b_preamble"].read_text(encoding="utf-8").rstrip()
    if not a.endswith(HANDOFF) or not b.endswith(HANDOFF):
        raise SystemExit("condition preambles do not share the exact common-task handoff")
    if a == b:
        raise SystemExit("condition preambles must be distinct")
    hashes = {name: sha256(path) for name, path in ARTIFACTS.items()}
    canonical = json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
    result = {
        "packet_integrity": "PASS",
        "algorithm": "sha256",
        "artifact_sha256": hashes,
        "canonical_packet_sha256": hashlib.sha256(canonical).hexdigest(),
        "note": "Both conditions use the same common task, protocol, clarification, schema, template, and fixture manifest; only the preamble differs."
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
