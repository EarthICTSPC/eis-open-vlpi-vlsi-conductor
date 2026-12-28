#!/usr/bin/env python3
"""Optional G4 model-assisted APOLLO run; requires the isolated GPU environment."""
import argparse
import json
import os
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apollo-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    apollo_dir = args.apollo_dir.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(apollo_dir))

    from apollo import ApolloRepair
    from prover.lean.verifier import verify_lean4_file

    config = apollo_dir / "configs" / "baseline_sampling_kimina_prover.py"
    repair = ApolloRepair(
        code=CODE,
        lemma_name="eis_apollo_repair_001",
        config=str(config),
        rec_depth=1,
        lean_version="v4.17.0",
        log_dir=str(output_dir / "apollo-logs"),
    )
    proof_path = Path(repair.run())
    proof = proof_path.read_text(encoding="utf-8")
    checked = verify_lean4_file(proof, lean_workspace=str(apollo_dir / "repl"), timeout=180)
    if not checked.get("complete") or checked.get("errors") or checked.get("sorries"):
        raise SystemExit(f"G4 BLOCKED/FAIL: final proof is not complete: {checked}")

    receipt = {
        "schema_version": "1.0.0",
        "gate": "G4",
        "status": "PASS",
        "upstream_revision": os.environ.get("APOLLO_REVISION", "UNRECORDED"),
        "proof_file": str(proof_path),
        "lean_pass": checked.get("pass"),
        "lean_complete": checked.get("complete"),
        "sorry_count": len(checked.get("sorries", [])),
        "error_count": len(checked.get("errors", [])),
        "verify_time_seconds": checked.get("verify_time"),
        "model_config": "baseline_sampling_kimina_prover.py",
        "claim_limit": "single model-assisted repair fixture; not benchmark reproduction",
    }
    (output_dir / "g4-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
