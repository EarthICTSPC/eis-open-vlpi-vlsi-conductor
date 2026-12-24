#!/usr/bin/env python3
"""G5.6 durable lease/task-state control shared by Conductor and fence proxy."""
from __future__ import annotations
import argparse,json,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"conductor_wood"))
from ledger import WoodLedger,GENESIS,canonical_json,sha256_text
from leases import acquire_lease

def connect(path):
 d=sqlite3.connect(path,timeout=30,isolation_level=None);d.row_factory=sqlite3.Row;d.execute("PRAGMA busy_timeout=30000");return d
def init(path):
 Path(path).parent.mkdir(parents=True,exist_ok=True);WoodLedger(path)
 d=connect(path)
 try:d.executescript("""
 CREATE TABLE IF NOT EXISTS g56_task_state(task_id TEXT PRIMARY KEY,state TEXT NOT NULL,completed_at_ms INTEGER,completed_by TEXT,fencing_token INTEGER);
 CREATE TABLE IF NOT EXISTS g56_proxy_idempotency(task_id TEXT NOT NULL,idempotency_key TEXT NOT NULL,request_sha256 TEXT NOT NULL,worker_id TEXT NOT NULL,fencing_token INTEGER NOT NULL,tool_name TEXT NOT NULL,PRIMARY KEY(task_id,idempotency_key));
 """)
 finally:d.close()
def append_tx(d,event_type,task,payload):
 raw=canonical_json(payload);ph=sha256_text(raw);p=d.execute("SELECT event_sha256 FROM events ORDER BY event_id DESC LIMIT 1").fetchone();prev=p["event_sha256"] if p else GENESIS
 eid=d.execute("SELECT COALESCE(MAX(event_id),0)+1 n FROM events").fetchone()["n"];eh=WoodLedger._event_hash(eid,event_type,task,ph,prev)
 d.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?)",(eid,event_type,task,raw,ph,prev,eh));return eh
def main():
 p=argparse.ArgumentParser();p.add_argument("--db",required=True);p.add_argument("--task",required=True);p.add_argument("--worker",default="");p.add_argument("--token",type=int,default=0);p.add_argument("--now",type=int,default=0);p.add_argument("--ttl",type=int,default=0);p.add_argument("command",choices=["init","acquire","complete","inspect"]);a=p.parse_args();init(a.db)
 if a.command=="init":r={"status":"INITIALIZED"}
 elif a.command=="acquire":r=acquire_lease(a.db,a.task,a.worker,a.now,a.ttl)
 elif a.command=="complete":
  d=connect(a.db)
  try:
   d.execute("BEGIN IMMEDIATE");lease=d.execute("SELECT * FROM lease_state WHERE task_id=?",(a.task,)).fetchone()
   if not lease or lease["owner"]!=a.worker or lease["fencing_token"]!=a.token or lease["expires_at_ms"]<=a.now:
    d.rollback();r={"status":"REJECTED","reason":"LEASE_NOT_CURRENT"}
   else:
    d.execute("INSERT INTO g56_task_state VALUES(?,?,?,?,?) ON CONFLICT(task_id) DO UPDATE SET state=excluded.state,completed_at_ms=excluded.completed_at_ms,completed_by=excluded.completed_by,fencing_token=excluded.fencing_token",(a.task,"COMPLETE",a.now,a.worker,a.token))
    eh=append_tx(d,"TASK_COMPLETED",a.task,{"task_id":a.task,"completed_at_ms":a.now,"worker_id":a.worker,"fencing_token":a.token})
    d.commit();r={"status":"COMPLETE","event_sha256":eh}
  except Exception:d.rollback();raise
  finally:d.close()
 else:
  d=connect(a.db)
  try:
   l=d.execute("SELECT * FROM lease_state WHERE task_id=?",(a.task,)).fetchone();s=d.execute("SELECT * FROM g56_task_state WHERE task_id=?",(a.task,)).fetchone()
   r={"lease":dict(l) if l else None,"task_state":dict(s) if s else None,"chain":WoodLedger(a.db).verify_chain(),"events":WoodLedger(a.db).task_events(a.task)}
  finally:d.close()
 print(json.dumps(r,sort_keys=True))
if __name__=="__main__":main()
