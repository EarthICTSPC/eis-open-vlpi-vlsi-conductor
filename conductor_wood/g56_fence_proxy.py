#!/usr/bin/env python3
"""EIS enforcement boundary: validate WoodLedger fence metadata before forwarding MCP."""
from __future__ import annotations
import hashlib,json,os,sqlite3,sys,urllib.error,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"conductor_wood"))
from ledger import WoodLedger,GENESIS,canonical_json,sha256_text
DB=os.environ["EIS_G56_DB"];UPSTREAM=os.environ.get("EIS_G56_UPSTREAM","https://api.sondahub.com/mcp");PORT=int(os.environ.get("EIS_G56_PROXY_PORT","3236"));LOG=os.environ.get("EIS_G56_PROXY_LOG","g56-proxy.jsonl")
Path(DB).parent.mkdir(parents=True,exist_ok=True);WoodLedger(DB)
def connect():
 d=sqlite3.connect(DB,timeout=30,isolation_level=None);d.row_factory=sqlite3.Row;d.execute("PRAGMA busy_timeout=30000");return d
def append_tx(d,event_type,task,payload):
 raw=canonical_json(payload);ph=sha256_text(raw);p=d.execute("SELECT event_sha256 FROM events ORDER BY event_id DESC LIMIT 1").fetchone();prev=p["event_sha256"] if p else GENESIS
 eid=d.execute("SELECT COALESCE(MAX(event_id),0)+1 n FROM events").fetchone()["n"];eh=WoodLedger._event_hash(eid,event_type,task,ph,prev)
 d.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?)",(eid,event_type,task,raw,ph,prev,eh));return eh
def log(entry):
 with open(LOG,"a",encoding="utf-8") as f:f.write(json.dumps(entry,sort_keys=True)+"\n")
def json_reply(handler,status,obj):
 b=json.dumps(obj,separators=(",",":")).encode();handler.send_response(status);handler.send_header("Content-Type","application/json");handler.send_header("Content-Length",str(len(b)));handler.end_headers();handler.wfile.write(b)
class Handler(BaseHTTPRequestHandler):
 protocol_version="HTTP/1.1"
 def log_message(self,*args):pass
 def do_POST(self):
  raw=self.rfile.read(int(self.headers.get("Content-Length","0")))
  try:m=json.loads(raw)
  except Exception:return json_reply(self,400,{"error":"INVALID_JSON"})
  method=m.get("method");params=m.get("params") or {};meta=params.get("_meta") or {}
  if method!="tools/call":
   return self.forward(raw,m,None)
  required=["eis.fence.token","eis.fence.epoch","eis.task.id","eis.attempt.id","eis.worker.id","eis.idempotency.key","eis.now.ms"]
  missing=[k for k in required if k not in meta]
  task=meta.get("eis.task.id","");token=meta.get("eis.fence.token");epoch=meta.get("eis.fence.epoch");worker=meta.get("eis.worker.id","");now=meta.get("eis.now.ms");key=meta.get("eis.idempotency.key","");tool=params.get("name","")
  reasons=[]
  if missing:reasons.append("MISSING_FENCE_METADATA")
  if not isinstance(token,int) or not isinstance(epoch,int) or token!=epoch:reasons.append("INVALID_OR_NONMONOTONIC_FENCE_EPOCH")
  if not isinstance(now,int):reasons.append("INVALID_LOGICAL_TIME")
  d=connect()
  try:
   d.execute("BEGIN IMMEDIATE")
   lease=d.execute("SELECT * FROM lease_state WHERE task_id=?",(task,)).fetchone()
   terminal=d.execute("SELECT * FROM g56_task_state WHERE task_id=?",(task,)).fetchone()
   idem=d.execute("SELECT * FROM g56_proxy_idempotency WHERE task_id=? AND idempotency_key=?",(task,key)).fetchone() if key else None
   if not lease or lease["owner"]!=worker or lease["fencing_token"]!=token or (isinstance(now,int) and lease["expires_at_ms"]<=now):reasons.append("STALE_OR_EXPIRED_FENCE")
   if terminal and terminal["state"]=="COMPLETE":reasons.append("TASK_TERMINAL")
   if idem:reasons.append("DUPLICATE_IDEMPOTENCY_KEY")
   if reasons:
    d.rollback();log({"event":"FENCE_REJECTED","task_id":task,"worker_id":worker,"token":token,"epoch":epoch,"tool":tool,"reasons":reasons,"idempotency_seen":bool(idem)})
    return json_reply(self,200,{"jsonrpc":"2.0","id":m.get("id"),"error":{"code":-32001,"message":"EIS fence proxy rejected request","data":{"reasons":reasons,"forwarded":False}}})
   digest=hashlib.sha256(raw).hexdigest()
   try:
    req=urllib.request.Request(UPSTREAM,data=raw,method="POST",headers={"Content-Type":self.headers.get("Content-Type","application/json"),"Accept":self.headers.get("Accept","application/json, text/event-stream"),"MCP-Protocol-Version":self.headers.get("MCP-Protocol-Version","2025-11-25")})
    with urllib.request.urlopen(req,timeout=25) as response:
     body=response.read();status=response.status;headers=dict(response.headers.items())
   except urllib.error.HTTPError as e:
    body=e.read();status=e.code;headers=dict(e.headers.items())
   except Exception as e:
    d.rollback();log({"event":"UPSTREAM_ERROR","task_id":task,"worker_id":worker,"token":token,"tool":tool,"error":str(e)})
    return json_reply(self,502,{"error":"UPSTREAM_ERROR","detail":str(e)})
   d.execute("INSERT INTO g56_proxy_idempotency VALUES(?,?,?,?,?,?)",(task,key,digest,worker,token,tool))
   append_tx(d,"EIS_PROXY_REQUEST_FORWARDED",task,{"task_id":task,"worker_id":worker,"fencing_token":token,"fence_epoch":epoch,"attempt_id":meta["eis.attempt.id"],"idempotency_key":key,"tool_name":tool,"request_sha256":digest,"upstream_status":status})
   d.commit()
   log({"event":"FORWARDED","task_id":task,"worker_id":worker,"token":token,"epoch":epoch,"tool":tool,"idempotency_key":key,"upstream_status":status,"request_sha256":digest})
   self.send_response(status)
   for h in ["Content-Type","X-Sondahub-Session","MCP-Protocol-Version"]:
    if header_value(headers,h):self.send_header(h,header_value(headers,h))
   self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
  except Exception:
   d.rollback();raise
  finally:d.close()
 def forward(self,raw,m,meta):
  try:
   req=urllib.request.Request(UPSTREAM,data=raw,method="POST",headers={"Content-Type":self.headers.get("Content-Type","application/json"),"Accept":self.headers.get("Accept","application/json, text/event-stream"),"MCP-Protocol-Version":self.headers.get("MCP-Protocol-Version","2025-11-25")})
   with urllib.request.urlopen(req,timeout=25) as response:body=response.read();status=response.status;headers=dict(response.headers.items())
   self.send_response(status)
   for h in ["Content-Type","MCP-Protocol-Version"]:
    if h in headers:self.send_header(h,headers[h])
   self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
  except urllib.error.HTTPError as e:
   body=e.read();self.send_response(e.code);self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
  except Exception as e:json_reply(self,502,{"error":"UPSTREAM_ERROR","detail":str(e)})
if __name__=="__main__":
 print(json.dumps({"proxy":"EIS-G56","port":PORT,"upstream":UPSTREAM}),flush=True)
 ThreadingHTTPServer(("127.0.0.1",PORT),Handler).serve_forever()
