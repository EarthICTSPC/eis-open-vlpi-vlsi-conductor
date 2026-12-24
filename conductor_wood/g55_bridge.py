#!/usr/bin/env python3
"""G5.5 bridge: Conductor WoodLedger + G5.4 lease/fence receiver operations."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"conductor_wood"))
from ledger import WoodLedger
from recovery import begin_remote_create, record_remote_task_observed, reconcile_remote_task, mark_remote_create_ambiguous
from leases import acquire_lease, fenced_remote_create, inspect_lease_state
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--db",required=True); p.add_argument("--task",required=True)
 p.add_argument("--attempt",default="g55-attempt-001"); p.add_argument("--key",required=True)
 p.add_argument("--worker",default=""); p.add_argument("--token",type=int,default=0)
 p.add_argument("--now",type=int,default=0); p.add_argument("--ttl",type=int,default=0)
 p.add_argument("--remote-id",default=""); p.add_argument("--reason",default="MCP_RESPONSE_LOST")
 p.add_argument("command",choices=["begin","acquire","create","observe","ambiguous","reconcile","inspect"])
 a=p.parse_args(); ledger=WoodLedger(a.db)
 try:
  if a.command=="begin": r=begin_remote_create(ledger,a.task,a.attempt,a.key)
  elif a.command=="acquire": r=acquire_lease(a.db,a.task,a.worker,a.now,a.ttl)
  elif a.command=="create": r=fenced_remote_create(a.db,a.task,a.worker,a.token,a.key,a.now)
  elif a.command=="observe": r=record_remote_task_observed(ledger,a.task,a.attempt,a.remote_id)
  elif a.command=="ambiguous":
   mark_remote_create_ambiguous(ledger,a.task,a.attempt,a.reason); r={"status":"AMBIGUOUS_RECORDED","automatic_retry_permitted":False}
  elif a.command=="reconcile": r=reconcile_remote_task(ledger,a.task,a.attempt,None)
  else:
   s=inspect_lease_state(a.db,a.task)
   r={"lease":s["lease"],"remote_task":s["remote_task"],"events":s["events"],"chain":s["chain"]}
  print(json.dumps(r,sort_keys=True)); return 0
 finally: del ledger
if __name__=="__main__": raise SystemExit(main())
