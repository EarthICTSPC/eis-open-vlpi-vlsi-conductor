"""Minimal local public-only Conductor Wood reference loop."""
from __future__ import annotations
import json, hashlib
from typing import Any, Callable
REJECT, INCONCLUSIVE, ACCEPT = "REJECT", "INCONCLUSIVE", "ACCEPT"

def canonical_digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()

def public_only_check(graph: dict[str, Any]) -> tuple[bool, str | None]:
    if graph.get("scope") != "PUBLIC_ONLY":
        return False, "PUBLIC_ONLY_POLICY_VIOLATION"
    def walk(node: Any) -> bool:
        if isinstance(node, dict):
            if "classification" in node and node["classification"] != "PUBLIC": return False
            if "artifact_ref" in node and "classification" not in node: return False
            return all(walk(v) for k,v in node.items() if k != "classification")
        if isinstance(node, list): return all(walk(x) for x in node)
        return True
    return (True, None) if walk(graph) else (False, "PUBLIC_ONLY_POLICY_VIOLATION")

def dispatch_public_task(graph: dict[str, Any], worker: Callable[[dict[str, Any]], Any]) -> Any:
    allowed, reason = public_only_check(graph)
    if not allowed: raise ValueError(reason or "PUBLIC_ONLY_POLICY_VIOLATION")
    return worker(graph)

def evaluate_lowering(graph: dict[str, Any], lowering_id: str) -> dict[str, Any]:
    findings: list[tuple[str,str]] = []
    allowed, reason = public_only_check(graph)
    if not allowed: return {"lowering_id":lowering_id,"verdict":REJECT,"reason_codes":[reason or "PUBLIC_ONLY_POLICY_VIOLATION"]}
    foundation, lift = graph.get("foundation",{}), graph.get("lift",{})
    state = foundation.get("state")
    if state == "REVOKED": findings.append((REJECT,"FOUNDATION_REVOKED"))
    elif state == "SUPERSEDED": findings.append((REJECT,"FOUNDATION_SUPERSEDED"))
    elif state != "ACCEPTED": findings.append((INCONCLUSIVE,"FOUNDATION_NOT_ACCEPTED"))
    theorem_by_id = {t.get("theorem_id"):t for t in foundation.get("theorems",[])}
    obligation_ids=set()
    for ob in lift.get("obligations",[]):
        obligation_ids.add(ob.get("obligation_id"))
        if ob.get("linkage") == "OUTSIDE_FOUNDATION": continue
        theorem=theorem_by_id.get(ob.get("theorem_id"))
        if theorem is None:
            findings.append((INCONCLUSIVE,"THEOREM_APPLICABILITY_EVIDENCE_MISSING")); continue
        if ob.get("statement_sha256") != theorem.get("statement_sha256"): findings.append((REJECT,"THEOREM_STATEMENT_DIGEST_MISMATCH"))
        if ob.get("assumption_set_sha256") != theorem.get("assumption_set_sha256"): findings.append((REJECT,"THEOREM_ASSUMPTION_DIGEST_MISMATCH"))
        domains=theorem.get("applicability",{}).get("application_domains")
        if not isinstance(domains,list): findings.append((INCONCLUSIVE,"THEOREM_APPLICABILITY_EVIDENCE_MISSING"))
        elif lift.get("application_domain") not in domains: findings.append((REJECT,"THEOREM_APPLICABILITY_MISMATCH"))
    lowering=next((x for x in graph.get("lowerings",[]) if x.get("lowering_id")==lowering_id),None)
    if lowering is None: return {"lowering_id":lowering_id,"verdict":REJECT,"reason_codes":["LOWERING_NOT_FOUND"]}
    embodiment=next((x for x in graph.get("embodiments",[]) if x.get("embodiment_id")==lowering.get("embodiment_id")),None)
    if embodiment is None or lowering.get("embodiment_sha256") != (embodiment or {}).get("sha256"): findings.append((REJECT,"EMBODIMENT_BINDING_MISMATCH"))
    mapped=lowering.get("mapped_obligation_ids",[])
    if len(mapped)!=len(set(mapped)) or set(mapped)!=obligation_ids: findings.append((REJECT,"OBLIGATION_MAPPING_INCOMPLETE"))
    evidence=lowering.get("evidence",[])
    if not evidence: findings.append((INCONCLUSIVE,"REFINEMENT_EVIDENCE_MISSING"))
    for record in evidence:
        if record.get("status")=="FAIL": findings.append((REJECT,"REQUIRED_CHECK_FAILED"))
        elif record.get("status")!="PASS": findings.append((INCONCLUSIVE,"REQUIRED_CHECK_NOT_EVALUATED"))
    rank={REJECT:0,INCONCLUSIVE:1,ACCEPT:2}
    verdict=min((v for v,_ in findings),key=lambda v:rank[v]) if findings else ACCEPT
    codes=sorted({c for _,c in findings})
    primary=min(findings,key=lambda item:(rank[item[0]],item[1]))[1] if findings else None
    return {"lowering_id":lowering_id,"verdict":verdict,"primary_reason_code":primary,"reason_codes":codes,"foundation_digest":foundation.get("sha256"),"lift_digest":lift.get("sha256"),"embodiment_id":lowering.get("embodiment_id")}

def evaluate_all(graph: dict[str, Any]) -> list[dict[str, Any]]:
    return [evaluate_lowering(graph,x["lowering_id"]) for x in graph.get("lowerings",[])]
