#!/usr/bin/env python3
"""Optional G4 APOLLO repair; requires a pre-provisioned local GPU/model environment."""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

CODE = r"""
import Mathlib
import Aesop
set_option maxHeartbeats 0
open BigOperators Real Nat Topology Rat

theorem eis_apollo_repair_001
  (a b : ℝ) (h₁ : a * b = 180) (h₂ : 2 * (a + b) = 54) :
  a ^ 2 + b ^ 2 = 369 := by
  have h3 : a + b = 27 := by
    rfl
  have h4 : (a + b) ^ 2 = 729 := by
    rw [h3]
    norm_num
  have expand : a ^ 2 + b ^ 2 = (a + b) ^ 2 - 2 * a * b := by
    ring
  have step1 : a ^ 2 + b ^ 2 = 729 - 2 * a * b := by
    rw [expand, h4]
  have step2 : 729 - 2 * a * b = 729 - 360 := by
    rw [h₁]
  have step3 : 729 - 360 = 369 := by
    norm_num
  exact step1.trans (step2.trans step3)
"""

EXPECTED_THEOREM = re.compile(
    r"theorem\s+eis_apollo_repair_001[\s\S]*?:=\s*by"
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalized_declaration(code: str) -> str:
    match = EXPECTED_THEOREM.search(code)
    if not match:
        raise RuntimeError("Expected theorem declaration is missing or was renamed")
    return " ".join(match.group(0).split())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apollo-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    apollo_dir = args.apollo_dir.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    model_path = os.environ.get("APOLLO_MODEL_PATH")
    if not model_path:
        raise SystemExit("G4 BLOCKED: APOLLO_MODEL_PATH must identify a pre-provisioned local model directory")
    model_dir = Path(model_path).expanduser().resolve()
    if not model_dir.is_dir():
        raise SystemExit(f"G4 BLOCKED: local model directory does not exist: {model_dir}")

    # Force offline model resolution: this gate must not silently download weights.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

    import torch
    import vllm

    if not torch.cuda.is_available() or torch.cuda.device_count() < 1:
        raise SystemExit("G4 BLOCKED: APOLLO upstream launcher requires at least one CUDA GPU")
    gpu_names = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]

    sys.path.insert(0, str(apollo_dir))
    from apollo import ApolloRepair
    from prover.lean.verifier import verify_lean4_file

    repl_dir = apollo_dir / "repl"
    if not (repl_dir / ".lake" / "build" / "bin" / "repl").exists():
        raise SystemExit("G4 BLOCKED: pinned APOLLO REPL executable is not built")

    initial = verify_lean4_file(CODE, lean_workspace=str(repl_dir), timeout=180)
    if not initial.get("errors"):
        raise SystemExit(f"G4 FAIL: repair fixture was not initially rejected by Lean: {initial}")
    if not normalized_declaration(CODE):
        raise SystemExit("G4 FAIL: frozen theorem declaration could not be identified")

    # APOLLO's upstream config points to a Hub model ID. Replace it with the
    # explicitly provisioned local path and keep the run offline.
    source_config = apollo_dir / "configs" / "baseline_sampling_kimina_prover.py"
    config_text = source_config.read_text(encoding="utf-8")
    config_text, replacements = re.subn(
        r"^model_path\s*=\s*['\"][^'\"]+['\"]\s*$",
        "model_path = " + repr(str(model_dir)),
        config_text,
        count=1,
        flags=re.MULTILINE,
    )
    if replacements != 1:
        raise SystemExit("G4 BLOCKED: could not safely override upstream model_path")
    local_config = output_dir / "eis-apollo-local-model-config.py"
    local_config.write_text(config_text, encoding="utf-8")

    repair = ApolloRepair(
        code=CODE,
        lemma_name="eis_apollo_repair_001",
        config=str(local_config),
        rec_depth=1,
        lean_version="v4.17.0",
        log_dir=str(output_dir / "apollo-logs"),
    )
    proof_path = Path(repair.run()).resolve()
    proof_bytes = proof_path.read_bytes()
    proof = proof_bytes.decode("utf-8")

    if normalized_declaration(proof) != normalized_declaration(CODE):
        raise SystemExit("G4 FAIL: APOLLO changed the frozen theorem statement")

    checked = verify_lean4_file(proof, lean_workspace=str(repl_dir), timeout=180)
    if not checked.get("complete") or checked.get("errors") or checked.get("sorries"):
        raise SystemExit(f"G4 FAIL: final proof is not complete: {checked}")

    receipt = {
        "schema_version": "1.0.0",
        "experiment_id": "EIS-APOLLO-LEAN-PROOF-REPAIR-001",
        "gate": "G4",
        "status": "PASS",
        "upstream_revision": os.environ.get("APOLLO_REVISION", "UNRECORDED"),
        "model_path": str(model_dir),
        "model_directory_name": model_dir.name,
        "model_config_sha256": sha256(local_config.read_bytes()),
        "input_fixture_sha256": sha256(CODE.encode("utf-8")),
        "final_proof_sha256": sha256(proof_bytes),
        "theorem_statement_unchanged": True,
        "initial_lean_rejected": True,
        "final_lean_pass": checked.get("pass"),
        "final_lean_complete": checked.get("complete"),
        "sorry_count": len(checked.get("sorries", [])),
        "error_count": len(checked.get("errors", [])),
        "verify_time_seconds": checked.get("verify_time"),
        "python_version": sys.version,
        "torch_version": torch.__version__,
        "vllm_version": vllm.__version__,
        "cuda_available": torch.cuda.is_available(),
        "gpu_count": torch.cuda.device_count(),
        "gpu_names": gpu_names,
        "offline_model_loading": True,
        "claim_limit": "single model-assisted repair fixture; not benchmark reproduction",
    }
    (output_dir / "g4-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
