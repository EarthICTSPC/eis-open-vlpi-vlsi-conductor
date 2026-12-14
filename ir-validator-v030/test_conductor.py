"""Positive + negative harness for the IR slice (v0.2.0/v0.3.0 draft)."""

from copy import deepcopy
import hashlib
import sys
import traceback

from conductor import (
    EVIDENCE_ASSUMED, EVIDENCE_DERIVED, EVIDENCE_FORMALLY_PROVED,
    LoweringRefused, SCHEMA_VERSION, VALIDATOR_VERSION,
    compute_content_hash, lower, validate_ir,
)


def _sha(s: str) -> str:
    return "sha256:" + hashlib.sha256(s.encode("utf-8")).hexdigest()


def resign(node: dict) -> dict:
    node["content_hash"] = compute_content_hash(node)
    return node


def _verification(tag: str, *, sorry: bool = False, extra_axiom: str | None = None) -> dict:
    observed = ["propext", "Classical.choice", "Quot.sound"]
    if sorry:
        observed.append("sorryAx")
    if extra_axiom:
        observed.append(extra_axiom)
    return {
        "validator_version": VALIDATOR_VERSION,
        "ci_workflow": "Lean CI",
        "run_id": f"run-{tag}",
        "artifact_name": "lean-evidence",
        "artifacts_sha256": {
            "commit_sha.txt": _sha(f"commit-txt-{tag}"),
            "sorry-gate.log": _sha(f"sorry-log-{tag}"),
            "axioms.log": _sha(f"axioms-log-{tag}"),
        },
        "gates": {
            "build_pass": True,
            "no_sorry_pass": not sorry,
            "axiom_policy_pass": (extra_axiom is None) and not sorry,
            "attestation_pass": True,
        },
        "policy_allowed_axioms": ["propext", "Classical.choice", "Quot.sound"],
        "observed_axioms": observed,
        "derived_evidence_class": (
            EVIDENCE_ASSUMED if sorry
            else EVIDENCE_DERIVED if extra_axiom
            else EVIDENCE_FORMALLY_PROVED
        ),
    }


def pseudo_real_node() -> dict:
    node = {
        "schema_version": SCHEMA_VERSION,
        "ir_id": "IR-OPTICS-PSEUDOREAL-UNITARY-001",
        "title": "Unitarity of pseudo-real diagonal matrix under unit-modulus entries",
        "lifting": {
            "system": "lean4",
            "toolchain": "leanprover/lean4:v4.36.0",
            "repo": "EarthICTSPC/physlib",
            "branch": "eis-optics-interference-001",
            "commit_sha": _sha("commit-PR"),
            "lake_manifest_sha256": _sha("lake-manifest-PR"),
            "module": "PhyslibAlpha.Optics.PseudoReal",
            "declaration": "Optics.pseudoRealDiag_unitary",
            "statement_sha256": _sha("statement-PR"),
        },
        "verification": _verification("PR"),
        "assumptions_and_exclusions": {
            "assumes": [
                "Index type n satisfies Fintype and DecidableEq",
                "For every mode i, sigma(i)^2 + tau(i)^2 = 1",
            ],
            "excludes": [
                "Existence of a pseudo-real decomposition for arbitrary matrices",
                "Constructive MZI or coupler mesh synthesis",
                "Optical loss, crosstalk, phase drift, or fabrication tolerances",
            ],
        },
        "lowering_contract": {
            "target_flow": "generic-photonic-lowering",
            "requires_human_signoff": True,
            "signoff_status": "PENDING",
            "bindings": [
                {"logical_param": "mode_index_i",
                 "physical_primitive": "waveguide_channel",
                 "units": "dimensionless_index",
                 "status": "UNBOUND"},
                {"logical_param": "pair(sigma_i, tau_i)",
                 "physical_primitive": "phase_and_amplitude_modulator_pair",
                 "units": "rad / normalized_gain",
                 "status": "UNBOUND"},
            ],
        },
    }
    return resign(node)


def test_signoff_exempt_when_flag_false_and_plan_annotated():
    node = deepcopy(pseudo_real_node())
    node["lowering_contract"]["requires_human_signoff"] = False
    for b in node["lowering_contract"]["bindings"]:
        b["status"] = "BOUND"
    resign(node)
    plan = lower(node)
    assert plan.get("signoff_exempted") is True


if __name__ == "__main__":
    tests = sorted((n, f) for n, f in globals().items()
                   if n.startswith("test_") and callable(f))
    failures = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except Exception:
            failures += 1
            print(f"FAIL  {name}")
            traceback.print_exc()
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    sys.exit(1 if failures else 0)
