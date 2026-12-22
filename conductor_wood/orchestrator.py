"""Public-only task intake, idempotent lifecycle and deterministic replay."""
from __future__ import annotations
import json
from typing import Any, Callable
from ledger import WoodLedger, canonical_json, sha256_text
from runtime import evaluate_all, public_only_check
EVALUATOR_VERSION="wood-local-evaluator/0.3.0"

def _verdict_records(task_id, snapshot_sha256, snapshot):
    records=[]
    for e in evaluate_all(snapshot):
        material={"task_id":task_id,"snapshot_sha256":snapshot_sha256,
          "evaluator_version":EVALUATOR_VERSION,"lowering_id":e["lowering_id"],
          "verdict":e["verdict"],"primary_reason_code":e.get("primary_reason_code"),
          "reason_codes":e.get("reason_codes",[]),"foundation_digest":e.get("foundation_digest"),
          "lift_digest":e.get("lift_digest"),"embodiment_id":e.get("embodiment_id")}
        records.append({"record_type":"WOOD_MACHINE_VERDICT",**material,
          "verdict_id":sha256_text(canonical_json(material))})
    return records

def replay_task(task_id: str, ledger: WoodLedger, crash_hook: Callable[[str],None]|None=None):
    integrity=ledger.verify_chain()
    if not integrity["valid"]: raise ValueError("LEDGER_INTEGRITY_FAILURE")
    events=ledger.task_events(task_id)
    snapshots=[e for e in events if e["event_type"]=="TASK_SNAPSHOT_ACCEPTED"]
    if not snapshots: raise KeyError("TASK_NOT_FOUND")
    sp=snapshots[0]["payload"]; raw=sp["snapshot_json"]
    if sha256_text(raw)!=sp["snapshot_sha256"]: raise ValueError("SNAPSHOT_DIGEST_MISMATCH")
    snapshot=json.loads(raw); allowed,reason=public_only_check(snapshot)
    if not allowed: raise ValueError(reason or "PUBLIC_ONLY_POLICY_VIOLATION")
    states={e["event_type"] for e in events}
    if "TASK_ACCEPTED" not in states:
        ledger.record_lifecycle(task_id,"TASK_ACCEPTED",snapshot_sha256=sp["snapshot_sha256"])
    if "TASK_EVALUATION_STARTED" not in states:
        ledger.record_lifecycle(task_id,"TASK_EVALUATION_STARTED",snapshot_sha256=sp["snapshot_sha256"])
    events=ledger.task_events(task_id)
    records=_verdict_records(task_id,sp["snapshot_sha256"],snapshot)
    existing={e["payload"].get("verdict_id"):e["payload"] for e in events
      if e["event_type"]=="CONDUCTOR_MACHINE_VERDICT"}
    for record in records:
        prior=existing.get(record["verdict_id"])
        if prior is not None:
            if canonical_json(prior)!=canonical_json(record): raise ValueError("RECORDED_VERDICT_DIVERGENCE")
            continue
        ledger.record_machine_verdict(record)
        if crash_hook: crash_hook("AFTER_VERDICT:"+record["lowering_id"])
    ledger.record_lifecycle(task_id,"TASK_RECONCILED",snapshot_sha256=sp["snapshot_sha256"],
      verdict_ids=[r["verdict_id"] for r in records])
    if not any(e["event_type"]=="TASK_COMPLETED" for e in ledger.task_events(task_id)):
        ledger.record_lifecycle(task_id,"TASK_COMPLETED",verdict_ids=[r["verdict_id"] for r in records])
    return {"task_id":task_id,"snapshot_sha256":sp["snapshot_sha256"],"verdicts":records,
      "replayed":True,"ledger_integrity":ledger.verify_chain()}

def intake_and_evaluate(task_id: str, graph: dict[str,Any], ledger: WoodLedger,
  worker: Callable[[dict[str,Any]],Any]|None=None, crash_hook: Callable[[str],None]|None=None):
    if not isinstance(task_id,str) or not task_id.strip(): raise ValueError("TASK_ID_REQUIRED")
    allowed,reason=public_only_check(graph)
    if not allowed: raise ValueError(reason or "PUBLIC_ONLY_POLICY_VIOLATION")
    raw=canonical_json(graph); snapshot=json.loads(raw); digest=sha256_text(raw)
    prior=ledger.task_events(task_id)
    snapshots=[e for e in prior if e["event_type"]=="TASK_SNAPSHOT_ACCEPTED"]
    if snapshots:
        if any(e["payload"]["snapshot_sha256"]!=digest for e in snapshots):
            raise ValueError("TASK_ID_REUSE_WITH_DIFFERENT_SNAPSHOT")
        return replay_task(task_id,ledger,crash_hook)
    ledger.record_task_snapshot(task_id,{"task_id":task_id,"scope":"PUBLIC_ONLY",
      "snapshot_json":raw,"snapshot_sha256":digest,"evaluator_version":EVALUATOR_VERSION})
    if crash_hook: crash_hook("AFTER_SNAPSHOT")
    ledger.record_lifecycle(task_id,"TASK_ACCEPTED",snapshot_sha256=digest)
    ledger.record_lifecycle(task_id,"TASK_EVALUATION_STARTED",snapshot_sha256=digest)
    if crash_hook: crash_hook("AFTER_EVALUATION_STARTED")
    if worker is not None and not any(e["event_type"]=="UNTRUSTED_WORKER_RESULT" for e in ledger.task_events(task_id)):
        try:
            result=worker(json.loads(raw))
            if not isinstance(result,dict): result={"worker_return_type":type(result).__name__}
            ledger.record_worker_result(task_id,result)
        except Exception as exc:
            ledger.record_worker_result(task_id,{"worker_exception_type":type(exc).__name__})
        if crash_hook: crash_hook("AFTER_WORKER_RESULT")
    result=replay_task(task_id,ledger,crash_hook)
    result["worker_result_recorded"]=any(e["event_type"]=="UNTRUSTED_WORKER_RESULT" for e in ledger.task_events(task_id))
    return result
