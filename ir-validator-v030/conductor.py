"""Fail-closed validator + lowering stub for the PhyslibAlpha optics IR slice (v0.3.0).

Changes from v0.2.0:
- Kind-separated rank tables (FORMAL_RANK vs EMPIRICAL_RANK) so empirical rank
  never masquerades as formal mathematical proof rank.
- Optional verify_against_logs helper to check node claims against raw
  sorry-gate.log and axioms.log text when available.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field

SCHEMA_VERSION = "0.1.0"
VALIDATOR_VERSION = "conductor-validator-0.3.0"

EVIDENCE_FORMALLY_PROVED = "FORMALLY_PROVED"
EVIDENCE_DERIVED = "DERIVED"
EVIDENCE_ASSUMED = "ASSUMED"

EVIDENCE_MEASURED = "MEASURED"
EVIDENCE_SIMULATED = "SIMULATED"
EVIDENCE_PROJECTED = "PROJECTED"

FORMAL_EVIDENCE = frozenset({EVIDENCE_FORMALLY_PROVED, EVIDENCE_DERIVED, EVIDENCE_ASSUMED})
EMPIRICAL_EVIDENCE = frozenset({EVIDENCE_MEASURED, EVIDENCE_SIMULATED, EVIDENCE_PROJECTED})

FORMAL_RANK = {
    EVIDENCE_ASSUMED: 0,
    EVIDENCE_DERIVED: 1,
    EVIDENCE_FORMALLY_PROVED: 2,
}

EMPIRICAL_RANK = {
    EVIDENCE_PROJECTED: 0,
    EVIDENCE_SIMULATED: 1,
    EVIDENCE_MEASURED: 2,
}

ALL_EVIDENCE_CLASSES = frozenset(FORMAL_RANK) | frozenset(EMPIRICAL_RANK)

BINDING_BOUND = "BOUND"
BINDING_UNBOUND = "UNBOUND"
SIGNOFF_APPROVED = "APPROVED"

GLOBAL_ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
REQUIRED_ARTIFACTS = ("commit_sha.txt", "sorry-gate.log", "axioms.log")
REQUIRED_LIFTING_FIELDS = (
    "system", "toolchain", "repo", "commit_sha",
    "lake_manifest_sha256", "module", "declaration", "statement_sha256",
)
REQUIRED_TOP = (
    "schema_version", "ir_id", "content_hash", "title",
    "lifting", "verification", "assumptions_and_exclusions", "lowering_contract",
)
REQUIRED_SECTIONS = ("lifting", "verification",
                     "assumptions_and_exclusions", "lowering_contract")
GATE_KEYS = ("build_pass", "no_sorry_pass", "axiom_policy_pass", "attestation_pass")


@dataclass
class ValidationResult:
    ok: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    derived_evidence_class: str | None = None

    def fail(self, code: str) -> None:
        self.ok = False
        self.errors.append(code)

    def warn(self, code: str) -> None:
        self.warnings.append(code)


class LoweringRefused(Exception):
    def __init__(self, reasons: list[str]):
        self.reasons = reasons
        super().__init__(reasons)


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_content_hash(node: dict) -> str:
    body = {k: v for k, v in node.items() if k != "content_hash"}
    return "sha256:" + hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()


def derive_evidence_class(verification: dict) -> str:
    gates = verification.get("gates", {}) or {}
    observed = set(verification.get("observed_axioms", []) or [])
    policy = set(verification.get("policy_allowed_axioms", []) or [])

    build_ok = gates.get("build_pass") is True
    sorry_ok = gates.get("no_sorry_pass") is True and "sorryAx" not in observed
    attest_ok = gates.get("attestation_pass") is True
    axiom_ok = gates.get("axiom_policy_pass") is True and observed.issubset(policy)

    if not (build_ok and sorry_ok and attest_ok):
        return EVIDENCE_ASSUMED
    if not axiom_ok:
        return EVIDENCE_DERIVED
    return EVIDENCE_FORMALLY_PROVED


def _is_str_list(v) -> bool:
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


def _rank_for_class(ev_class: str, kind: str | None) -> tuple[str, int] | None:
    if ev_class in FORMAL_RANK and kind in (None, "formal"):
        return ("formal", FORMAL_RANK[ev_class])
    if ev_class in EMPIRICAL_RANK and kind in (None, "empirical"):
        return ("empirical", EMPIRICAL_RANK[ev_class])
    return None


def verify_against_logs(node: dict, sorry_log: str, axioms_log: str) -> list[str]:
    """Cross-check node gate/axiom claims against raw log contents."""
    mismatches: list[str] = []
    verification = node.get("verification", {}) if isinstance(node, dict) else {}
    gates = verification.get("gates", {}) if isinstance(verification, dict) else {}
    observed = set(verification.get("observed_axioms", []) or [])

    sorry_found_in_log = bool(re.search(r"\b(sorry|admit)\b", sorry_log)) and (
        "PASS: no sorry/admit" not in sorry_log
    )
    sorry_ax_in_log = "sorryAx" in axioms_log

    if (sorry_found_in_log or sorry_ax_in_log) and gates.get("no_sorry_pass") is True:
        mismatches.append("LOG_MISMATCH:no_sorry_pass_true_but_sorry_or_sorryAx_in_logs")
    if sorry_ax_in_log and "sorryAx" not in observed:
        mismatches.append("LOG_MISMATCH:sorryAx_in_axioms_log_but_missing_in_observed_axioms")
    return mismatches


def validate_ir(node) -> ValidationResult:
    result = ValidationResult()

    if not isinstance(node, dict):
        result.fail("INVALID_ROOT_TYPE")
        return result

    if node.get("schema_version") != SCHEMA_VERSION:
        result.fail("SCHEMA_VERSION_UNSUPPORTED")

    for f in REQUIRED_TOP:
        if f not in node:
            result.fail(f"MISSING_FIELD:{f}")
    if not result.ok:
        return result

    for section in REQUIRED_SECTIONS:
        if not isinstance(node.get(section), dict):
            result.fail(f"INVALID_SECTION_TYPE:{section}")
    if not result.ok:
        return result

    if node["content_hash"] != compute_content_hash(node):
        result.fail("CONTENT_HASH_MISMATCH")

    lifting = node["lifting"]
    for f in REQUIRED_LIFTING_FIELDS:
        if not lifting.get(f):
            result.fail(f"MISSING_PROVENANCE:lifting.{f}")

    if lifting.get("system") != "lean4":
        result.fail("UNSUPPORTED_LIFTING_SYSTEM")

    verification = node["verification"]

    artifacts = verification.get("artifacts_sha256")
    if not isinstance(artifacts, dict):
        result.fail("INVALID_SECTION_TYPE:verification.artifacts_sha256")
    else:
        for a in REQUIRED_ARTIFACTS:
            v = artifacts.get(a)
            if not isinstance(v, str) or not v.startswith("sha256:"):
                result.fail(f"MISSING_PROVENANCE:verification.artifacts_sha256.{a}")

    gates = verification.get("gates")
    if not isinstance(gates, dict):
        result.fail("INVALID_GATES_TYPE")
        gates = {}
    else:
        for g in GATE_KEYS:
            if g in gates and not isinstance(gates[g], bool):
                result.fail(f"NON_BOOL_GATE:{g}")

    observed_raw = verification.get("observed_axioms")
    policy_raw = verification.get("policy_allowed_axioms")
    if not _is_str_list(observed_raw):
        result.fail("INVALID_SECTION_TYPE:verification.observed_axioms")
        observed: set[str] = set()
    else:
        observed = set(observed_raw)

    if not _is_str_list(policy_raw):
        result.fail("INVALID_SECTION_TYPE:verification.policy_allowed_axioms")
        policy: set[str] = set()
    else:
        policy = set(policy_raw)

    if not policy.issubset(GLOBAL_ALLOWED_AXIOMS):
        result.fail("POLICY_EXCEEDS_GLOBAL_ALLOWLIST")

    if "sorryAx" in observed and gates.get("no_sorry_pass") is True:
        result.fail("INCONSISTENT_GATES:no_sorry_pass_true_with_sorryAx")
    if not observed.issubset(policy) and gates.get("axiom_policy_pass") is True:
        result.fail("INCONSISTENT_GATES:axiom_policy_pass_true_with_disallowed_axiom")

    computed = derive_evidence_class(verification)
    result.derived_evidence_class = computed
    authored = verification.get("derived_evidence_class")
    if authored not in ALL_EVIDENCE_CLASSES:
        result.fail("INVALID_EVIDENCE_CLASS")
    elif authored != computed:
        result.fail("EVIDENCE_CLASS_MISMATCH")
    if computed != EVIDENCE_FORMALLY_PROVED:
        result.warn(f"EVIDENCE_DOWNGRADED:{computed}")

    if computed not in FORMAL_EVIDENCE:
        result.fail("EVIDENCE_KIND_MISMATCH:lean4_requires_formal_class")

    excludes = node["assumptions_and_exclusions"].get("excludes")
    if not isinstance(excludes, list) or not excludes:
        result.fail("EMPTY_EXCLUSIONS")

    lc = node["lowering_contract"]
    if "requires_human_signoff" in lc and not isinstance(lc["requires_human_signoff"], bool):
        result.fail("INVALID_SIGNOFF_FLAG")

    bindings = lc.get("bindings")
    if not isinstance(bindings, list) or not bindings:
        result.fail("MISSING_LOWERING_BINDINGS")
    else:
        for i, b in enumerate(bindings):
            if not isinstance(b, dict):
                result.fail(f"INVALID_BINDING_TYPE:bindings[{i}]")
                continue
            for f in ("logical_param", "physical_primitive", "units"):
                if not isinstance(b.get(f), str) or not b.get(f):
                    result.fail(f"MISSING_BINDING_FIELD:bindings[{i}].{f}")
            if b.get("status") not in (BINDING_BOUND, BINDING_UNBOUND):
                result.fail(f"INVALID_BINDING_STATUS:bindings[{i}]")

    return result


def lower(
    node,
    *,
    min_evidence: str = EVIDENCE_FORMALLY_PROVED,
    require_kind: str | None = None,
) -> dict:
    vr = validate_ir(node)
    reasons: list[str] = list(vr.errors)

    if not isinstance(node, dict):
        raise LoweringRefused(reasons)

    if require_kind not in (None, "formal", "empirical"):
        reasons.append("INVALID_REQUIRE_KIND")
    elif min_evidence not in ALL_EVIDENCE_CLASSES:
        reasons.append("INVALID_MIN_EVIDENCE_CLASS")
    elif vr.derived_evidence_class is not None:
        if require_kind == "formal" and vr.derived_evidence_class not in FORMAL_EVIDENCE:
            reasons.append("EVIDENCE_KIND_MISMATCH:require_formal")
        elif require_kind == "empirical" and vr.derived_evidence_class not in EMPIRICAL_EVIDENCE:
            reasons.append("EVIDENCE_KIND_MISMATCH:require_empirical")
        else:
            effective_kind = require_kind or (
                "formal" if vr.derived_evidence_class in FORMAL_EVIDENCE else "empirical"
            )
            cur_pair = _rank_for_class(vr.derived_evidence_class, effective_kind)
            min_pair = _rank_for_class(min_evidence, effective_kind)
            if cur_pair is None or min_pair is None:
                reasons.append(f"EVIDENCE_KIND_MISMATCH:{vr.derived_evidence_class}_vs_{min_evidence}")
            elif cur_pair[1] < min_pair[1]:
                reasons.append(f"EVIDENCE_BELOW_MINIMUM:{vr.derived_evidence_class}")

    lc = node.get("lowering_contract") or {}
    if not isinstance(lc, dict):
        lc = {}

    requires_signoff = lc.get("requires_human_signoff", True)
    signoff_exempted = False
    if not isinstance(requires_signoff, bool):
        reasons.append("INVALID_SIGNOFF_FLAG")
    elif requires_signoff:
        if lc.get("signoff_status") != SIGNOFF_APPROVED:
            reasons.append("SIGNOFF_NOT_APPROVED")
    else:
        signoff_exempted = True

    bindings = lc.get("bindings") or []
    if not isinstance(bindings, list):
        bindings = []
    for b in bindings:
        if not isinstance(b, dict):
            reasons.append("BINDING_UNBOUND:<malformed>")
            continue
        if b.get("status") != BINDING_BOUND:
            reasons.append(f"BINDING_UNBOUND:{b.get('logical_param', '<unknown>')}")

    if reasons:
        raise LoweringRefused(reasons)

    plan = {
        "ir_id": node["ir_id"],
        "evidence_class": vr.derived_evidence_class,
        "target_flow": lc.get("target_flow"),
        "physical_bindings": [
            {
                "logical_param": b["logical_param"],
                "physical_primitive": b["physical_primitive"],
                "units": b["units"],
            }
            for b in bindings
        ],
        "provenance": {
            "declaration": node["lifting"]["declaration"],
            "commit_sha": node["lifting"]["commit_sha"],
            "statement_sha256": node["lifting"]["statement_sha256"],
        },
    }
    if signoff_exempted:
        plan["signoff_exempted"] = True
    return plan
