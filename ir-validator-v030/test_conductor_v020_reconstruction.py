"""Positive + negative harness for the IR slice (v0.2.0, with documented v0.3.0 test corrections).

Run with:  python test_conductor_v020_reconstruction.py
Or:        pytest -q test_conductor_v020_reconstruction.py

Reconstruction provenance:
- Test cases and fixtures are transcribed from the complete v0.2.0 source
  supplied by the project owner in the conversation.
- v0.3.0 correction 1: sorry=True makes axiom_policy_pass=False, and the
  sorry negative test checks the honest ASSUMED classification.
- v0.3.0 correction 2: the signoff-exemption test checks the plan annotation.
"""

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


def balanced_detection_node() -> dict:
    node = {
        "schema_version": SCHEMA_VERSION,
        "ir_id": "IR-OPTICS-BALANCEDDET-XTERM-001",
        "title": "Balanced-detection cross-term identity for two-mode interference",
        "lifting": {
            "system": "lean4",
            "toolchain": "leanprover/lean4:v4.36.0",
            "repo": "EarthICTSPC/physlib",
            "branch": "eis-optics-interference-001",
            "commit_sha": _sha("commit-BD"),
            "lake_manifest_sha256": _sha("lake-manifest-BD"),
            "module": "PhyslibAlpha.Optics.Interference",
            "declaration": "Optics.balancedDetection_opticalCrossTerm",
            "statement_sha256": _sha("statement-BD"),
        },
        "verification": _verification("BD"),
        "assumptions_and_exclusions": {
            "assumes": [
                "Two optical input fields E1, E2 incident on an ideal 50/50 beam splitter",
                "Two photodiodes with matched responsivity R and zero dark current",
                "Subtraction performed on photocurrents, not on optical powers",
            ],
            "excludes": [
                "Sign convention: cross-term sign is fixed by the declared photocurrent "
                "convention; opposite convention flips the sign",
                "Factor-of-2 vs factor-of-4 depends on power vs field normalization; "
                "only one convention is proven here",
                "Imbalanced splitting ratio and non-ideal coupler phase offsets",
                "Common-mode rejection ratio (CMRR) and detector saturation",
                "Fiber/waveguide loss, dispersion, and polarization drift",
            ],
        },
        "lowering_contract": {
            "target_flow": "generic-photonic-lowering",
            "requires_human_signoff": True,
            "signoff_status": "PENDING",
            "bindings": [
                {"logical_param": "field_E1",
                 "physical_primitive": "input_waveguide_port",
                 "units": "sqrt(W)", "status": "UNBOUND"},
                {"logical_param": "field_E2",
                 "physical_primitive": "input_waveguide_port",
                 "units": "sqrt(W)", "status": "UNBOUND"},
                {"logical_param": "photocurrent_subtraction",
                 "physical_primitive": "balanced_photodetector_pair",
                 "units": "A", "status": "UNBOUND"},
            ],
        },
    }
    return resign(node)


def ready(node: dict) -> dict:
    node = deepcopy(node)
    node["lowering_contract"]["signoff_status"] = "APPROVED"
    for b in node["lowering_contract"]["bindings"]:
        b["status"] = "BOUND"
    return resign(node)


# ---------------------------------------------------------------------------
# Positive
# ---------------------------------------------------------------------------

def test_pseudoreal_positive_validate():
    vr = validate_ir(pseudo_real_node())
    assert vr.ok, vr.errors
    assert vr.derived_evidence_class == EVIDENCE_FORMALLY_PROVED


def test_pseudoreal_positive_lower():
    plan = lower(ready(pseudo_real_node()))
    assert plan["evidence_class"] == EVIDENCE_FORMALLY_PROVED
    assert len(plan["physical_bindings"]) == 2


def test_balanced_detection_positive_validate():
    vr = validate_ir(balanced_detection_node())
    assert vr.ok, vr.errors
    assert vr.derived_evidence_class == EVIDENCE_FORMALLY_PROVED


def test_balanced_detection_positive_lower():
    plan = lower(ready(balanced_detection_node()))
    assert plan["ir_id"] == "IR-OPTICS-BALANCEDDET-XTERM-001"
    assert len(plan["physical_bindings"]) == 3


# ---------------------------------------------------------------------------
# Negative: sorry, axiom, exclusions, bindings, signoff
# ---------------------------------------------------------------------------

def test_negative_sorry_overclaim_rejected():
    node = deepcopy(pseudo_real_node())
    node["verification"] = _verification("PR", sorry=True)
    node["verification"]["derived_evidence_class"] = EVIDENCE_FORMALLY_PROVED  # overclaim
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "EVIDENCE_CLASS_MISMATCH" in vr.errors
    assert vr.derived_evidence_class == EVIDENCE_ASSUMED


def test_negative_sorry_honest_blocks_lowering():
    node = deepcopy(pseudo_real_node())
    node["verification"] = _verification("PR", sorry=True)  # honest ASSUMED
    node = ready(node)
    try:
        lower(node)
        raise AssertionError("ASSUMED must not lower at default threshold")
    except LoweringRefused as e:
        assert any(r.startswith("EVIDENCE_BELOW_MINIMUM:") for r in e.reasons)


def test_negative_unexpected_axiom_overclaim_rejected():
    node = deepcopy(pseudo_real_node())
    node["verification"] = _verification("PR", extra_axiom="funext")
    node["verification"]["derived_evidence_class"] = EVIDENCE_FORMALLY_PROVED
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "EVIDENCE_CLASS_MISMATCH" in vr.errors
    assert vr.derived_evidence_class == EVIDENCE_DERIVED


def test_honest_derived_blocks_default_but_opt_in_succeeds():
    node = deepcopy(pseudo_real_node())
    node["verification"] = _verification("PR", extra_axiom="funext")
    node = ready(node)
    try:
        lower(node)
        raise AssertionError("DERIVED should not lower at FORMALLY_PROVED threshold")
    except LoweringRefused as e:
        assert any(r.startswith("EVIDENCE_BELOW_MINIMUM:") for r in e.reasons)
    plan = lower(node, min_evidence=EVIDENCE_DERIVED)
    assert plan["evidence_class"] == EVIDENCE_DERIVED


def test_negative_empty_excludes_rejected():
    node = deepcopy(balanced_detection_node())
    node["assumptions_and_exclusions"]["excludes"] = []
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "EMPTY_EXCLUSIONS" in vr.errors


def test_negative_unbound_binding_with_approved_signoff():
    node = deepcopy(balanced_detection_node())
    node["lowering_contract"]["signoff_status"] = "APPROVED"
    resign(node)
    try:
        lower(node)
        raise AssertionError("unbound bindings must block lowering")
    except LoweringRefused as e:
        assert "SIGNOFF_NOT_APPROVED" not in e.reasons
        assert sum(r.startswith("BINDING_UNBOUND:") for r in e.reasons) == 3


def test_negative_missing_signoff_with_bound_bindings():
    node = deepcopy(balanced_detection_node())
    for b in node["lowering_contract"]["bindings"]:
        b["status"] = "BOUND"
    resign(node)  # signoff still PENDING
    try:
        lower(node)
        raise AssertionError("PENDING signoff must block lowering")
    except LoweringRefused as e:
        assert "SIGNOFF_NOT_APPROVED" in e.reasons
        assert not any(r.startswith("BINDING_UNBOUND:") for r in e.reasons)


# ---------------------------------------------------------------------------
# Hardening (v0.2.0 additions)
# ---------------------------------------------------------------------------

def test_negative_root_not_dict():
    vr = validate_ir(["not", "a", "dict"])
    assert not vr.ok
    assert "INVALID_ROOT_TYPE" in vr.errors


def test_negative_section_not_dict():
    node = deepcopy(pseudo_real_node())
    node["lifting"] = "not-a-dict"
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "INVALID_SECTION_TYPE:lifting" in vr.errors


def test_negative_gates_not_dict():
    node = deepcopy(pseudo_real_node())
    node["verification"]["gates"] = ["build_pass"]
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "INVALID_GATES_TYPE" in vr.errors


def test_negative_non_bool_gate():
    node = deepcopy(pseudo_real_node())
    node["verification"]["gates"]["build_pass"] = "true"  # string, not bool
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "NON_BOOL_GATE:build_pass" in vr.errors


def test_negative_int_gate_not_accepted():
    node = deepcopy(pseudo_real_node())
    node["verification"]["gates"]["no_sorry_pass"] = 1  # int, not bool
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "NON_BOOL_GATE:no_sorry_pass" in vr.errors


def test_negative_artifact_digest_not_prefixed():
    node = deepcopy(pseudo_real_node())
    node["verification"]["artifacts_sha256"]["axioms.log"] = "abc123"  # no sha256: prefix
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "MISSING_PROVENANCE:verification.artifacts_sha256.axioms.log" in vr.errors


def test_negative_non_lean4_lifting_unsupported():
    node = deepcopy(pseudo_real_node())
    node["lifting"]["system"] = "eda-vendor-simulator"
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "UNSUPPORTED_LIFTING_SYSTEM" in vr.errors


def test_negative_requires_signoff_false_with_pending_refuses_via_plan():
    # Explicit False is honored: no SIGNOFF_NOT_APPROVED, plan is annotated.
    node = deepcopy(balanced_detection_node())
    node["lowering_contract"]["requires_human_signoff"] = False
    for b in node["lowering_contract"]["bindings"]:
        b["status"] = "BOUND"
    resign(node)
    plan = lower(node)
    assert plan.get("signoff_exempted") is True


def test_negative_missing_requires_signoff_flag_defaults_to_required():
    node = deepcopy(pseudo_real_node())
    del node["lowering_contract"]["requires_human_signoff"]
    for b in node["lowering_contract"]["bindings"]:
        b["status"] = "BOUND"
    resign(node)  # signoff still PENDING
    try:
        lower(node)
        raise AssertionError("missing flag must default to required")
    except LoweringRefused as e:
        assert "SIGNOFF_NOT_APPROVED" in e.reasons


def test_negative_non_bool_requires_signoff_flag():
    node = deepcopy(pseudo_real_node())
    node["lowering_contract"]["requires_human_signoff"] = "yes"
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "INVALID_SIGNOFF_FLAG" in vr.errors


def test_require_kind_formal_accepts_formal_node():
    plan = lower(ready(pseudo_real_node()), require_kind="formal")
    assert plan["evidence_class"] == EVIDENCE_FORMALLY_PROVED


def test_require_kind_empirical_refuses_formal_node():
    try:
        lower(ready(pseudo_real_node()), require_kind="empirical")
        raise AssertionError("lean4 node cannot satisfy require_kind=empirical")
    except LoweringRefused as e:
        assert "EVIDENCE_KIND_MISMATCH:require_empirical" in e.reasons


def test_negative_invalid_require_kind():
    try:
        lower(ready(pseudo_real_node()), require_kind="plausible")
        raise AssertionError("invalid require_kind must refuse")
    except LoweringRefused as e:
        assert "INVALID_REQUIRE_KIND" in e.reasons


# ---------------------------------------------------------------------------
# Defense-in-depth
# ---------------------------------------------------------------------------

def test_negative_content_hash_tamper():
    node = pseudo_real_node()
    node["title"] = "tampered after hashing"
    vr = validate_ir(node)
    assert not vr.ok
    assert "CONTENT_HASH_MISMATCH" in vr.errors


def test_negative_policy_cannot_be_loosened_by_node():
    node = deepcopy(pseudo_real_node())
    node["verification"]["policy_allowed_axioms"] = [
        "propext", "Classical.choice", "Quot.sound", "funext",
    ]
    node["verification"]["observed_axioms"] = [
        "propext", "Classical.choice", "Quot.sound", "funext",
    ]
    node["verification"]["gates"]["axiom_policy_pass"] = True
    node["verification"]["derived_evidence_class"] = EVIDENCE_FORMALLY_PROVED
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "POLICY_EXCEEDS_GLOBAL_ALLOWLIST" in vr.errors


def test_negative_inconsistent_gates_sorry():
    node = deepcopy(pseudo_real_node())
    node["verification"] = _verification("PR", sorry=True)
    node["verification"]["gates"]["no_sorry_pass"] = True  # lies
    resign(node)
    vr = validate_ir(node)
    assert not vr.ok
    assert "INCONSISTENT_GATES:no_sorry_pass_true_with_sorryAx" in vr.errors


# ---------------------------------------------------------------------------
# Standalone runner
# ---------------------------------------------------------------------------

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
