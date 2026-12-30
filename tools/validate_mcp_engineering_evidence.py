#!/usr/bin/env python3
"""Validate EIS evidence examples structurally and semantically; no runtime IAM claim."""
import copy, json, sys
from datetime import datetime
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema/community/eis-mcp-engineering-evidence-record.schema.json"
EX = ROOT / "examples/mcp-engineering-evidence"
def load(name): return json.loads((EX/name).read_text())
def parse_time(value): return datetime.fromisoformat(value.replace("Z","+00:00"))
def semantic(a,s,e):
    errors=[]
    if s["assignment_id"] != a["assignment_id"] or e["assignment_id"] != a["assignment_id"]: errors.append("assignment linkage mismatch")
    if e["submission_record_id"] != s["record_id"]: errors.append("submission linkage mismatch")
    if not (parse_time(a["created_at"]) <= parse_time(s["created_at"]) <= parse_time(e["created_at"])): errors.append("record timestamps out of order")
    ids=[a["assigner"]["identity_id"],s["submitter"]["identity_id"],e["reproduction"]["worker"]["identity_id"],e["examiner"]["identity_id"],e["acceptance_decision"]["authority"]["identity_id"]]
    if len(ids) != len(set(ids)): errors.append("assigner/submitter/reproducer/examiner/acceptance identities must be distinct")
    roles=[a["assigner"]["role"],s["submitter"]["role"],e["reproduction"]["worker"]["role"],e["examiner"]["role"],e["acceptance_decision"]["authority"]["role"]]
    if roles != ["assigner","submitter","reproduction_worker","examiner","acceptance_authority"]: errors.append("role assignment mismatch")
    artifact_ids={x["artifact_id"] for x in s["artifacts"]}
    for claim in s["claims"]:
        if not set(claim.get("evidence_artifact_ids",[])) <= artifact_ids: errors.append("claim references unknown artifact")
    if e["recommendation"] == "ACCEPT" and e["reproduction"]["status"] != "REPRODUCED": errors.append("ACCEPT recommendation requires REPRODUCED status")
    if e["acceptance_decision"]["status"] == "ACCEPTED" and e["recommendation"] != "ACCEPT": errors.append("acceptance cannot contradict examination recommendation")
    return errors
def main():
    schema=json.loads(SCHEMA.read_text()); Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema,format_checker=FormatChecker())
    a,s,e=(load(n) for n in ["assignment.example.json","submission.example.json","examination.example.json"])
    for name,obj in zip(["assignment","submission","examination"],[a,s,e]):
        errs=list(validator.iter_errors(obj))
        if errs: raise SystemExit(f"SCHEMA_FAIL {name}: "+ "; ".join(x.message for x in errs))
    sem=semantic(a,s,e)
    if sem: raise SystemExit("SEMANTIC_FAIL: "+"; ".join(sem))
    print("POSITIVE_SCHEMA_AND_SEMANTIC_PASS: 3 records")
    cases=[]
    x=copy.deepcopy(s); del x["submitter"]; cases.append(("missing_identity",a,x,e,"schema"))
    x=copy.deepcopy(s); x["artifacts"][0]["sha256"]="bad"; cases.append(("bad_digest_shape",a,x,e,"schema"))
    x=copy.deepcopy(e); x["recommendation"]="INVALID"; cases.append(("invalid_disposition",a,s,x,"schema"))
    x=copy.deepcopy(e); x["assignment_id"]="OTHER"; cases.append(("assignment_link_mismatch",a,s,x,"semantic"))
    x=copy.deepcopy(e); x["submission_record_id"]="OTHER"; cases.append(("submission_link_mismatch",a,s,x,"semantic"))
    x=copy.deepcopy(e); x["examiner"]["identity_id"]=s["submitter"]["identity_id"]; cases.append(("submitter_self_examines",a,s,x,"semantic"))
    x=copy.deepcopy(e); x["acceptance_decision"]["authority"]["identity_id"]=s["submitter"]["identity_id"]; cases.append(("submitter_self_approves",a,s,x,"semantic"))
    for name,aa,ss,ee,kind in cases:
        bad= list(validator.iter_errors(aa))+list(validator.iter_errors(ss))+list(validator.iter_errors(ee))
        if kind=="semantic": bad += [type("Err",(),{"message":m})() for m in semantic(aa,ss,ee)]
        if not bad: raise SystemExit(f"NEGATIVE_FIXTURE_UNEXPECTED_PASS: {name}")
        print(f"EXPECTED_REJECTION: {name} ({kind})")
    print("NEGATIVE_FIXTURES_PASS: 7/7")
if __name__=="__main__": main()
