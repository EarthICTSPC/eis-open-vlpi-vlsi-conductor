#!/usr/bin/env python3
"""G5.8 WoodLedger-backed EIS fence proxy for an independently hosted MCP peer."""
import hashlib,json,os,sqlite3,time,urllib.error,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT/"conductor_wood"))
from ledger import WoodLedger
from leases import proxy_forward_transaction
DB=os.environ["EIS_G58_LEDGER_DB"]; TASK=os.environ["EIS_G58_TASK"]
ATTEMPT=os.environ["EIS_G58_ATTEMPT"]; UPSTREAM=os.environ["EIS_G58_UPSTREAM"]
PORT=int(os.environ.get("EIS_G58_PROXY_PORT","3248")); LOG=os.environ.get("EIS_G58_PROXY_LOG","g58-proxy.jsonl")
ledger=WoodLedger(DB)
def rpc_error(rid,code,message): return {"jsonrpc":"2.0","id":rid,"error":{"code":code,"message":message}}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_json(self,status,obj):
        raw=json.dumps(obj,separators=(",",":")).encode(); self.send_response(status)
        self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(raw)))
        self.end_headers(); self.wfile.write(raw)
    def do_POST(self):
        raw=self.rfile.read(int(self.headers.get("Content-Length","0")))
        try: msg=json.loads(raw)
        except Exception: self.send_json(400,{"error":"invalid JSON"}); return
        method=msg.get("method",""); params=msg.get("params") or {}; rid=msg.get("id")
        if method!="tools/call": self.forward(raw); return
        meta=params.get("_meta") or {}; fence=meta.get("com.earthictspc/eisFence") or {}
        required=("taskId","attemptId","workerId","token","epoch","idempotencyKey")
        if any(k not in fence for k in required):
            ledger.append("EIS_FENCE_PROXY_REJECTED",TASK,{"task_id":TASK,"request_id":rid,"decision":"REJECT","reason":"FENCE_METADATA_MISSING","method":method,"tool":params.get("name")})
            self.send_json(403,rpc_error(rid,-32003,"EIS_FENCE_METADATA_MISSING")); return
        if (fence["taskId"]!=TASK or fence["attemptId"]!=ATTEMPT or
            not isinstance(fence["token"],int) or not isinstance(fence["epoch"],int) or
            fence["epoch"]!=fence["token"] or not fence["workerId"] or not fence["idempotencyKey"]):
            ledger.append("EIS_FENCE_PROXY_REJECTED",TASK,{"task_id":TASK,"request_id":rid,"decision":"REJECT","reason":"FENCE_METADATA_INVALID","tool":params.get("name")})
            self.send_json(403,rpc_error(rid,-32003,"EIS_FENCE_METADATA_INVALID")); return
        if fence["workerId"]=="worker-A":
            with open(LOG,"a",encoding="utf-8") as f:
                f.write(json.dumps({"event":"REQUEST_HELD_BEFORE_AUTHORIZATION","tool":params.get("name"),"token":fence["token"],"request_id":rid})+"\n")
            deadline=time.monotonic()+30; takeover=False
            while time.monotonic()<deadline:
                check=sqlite3.connect(DB,timeout=5)
                try:
                    row=check.execute("SELECT fencing_token FROM lease_state WHERE task_id=?",(TASK,)).fetchone()
                    takeover=bool(row and row[0]>fence["token"])
                finally: check.close()
                if takeover: break
                time.sleep(.025)
            if not takeover:
                self.send_json(504,rpc_error(rid,-32005,"FENCE_TAKEOVER_NOT_OBSERVED")); return
        def upstream():
            headers={k:v for k,v in self.headers.items() if k.lower() not in {"host","content-length","connection"}}
            req=urllib.request.Request(UPSTREAM,data=raw,headers=headers,method="POST")
            try:
                with urllib.request.urlopen(req,timeout=20) as r:
                    body=r.read(); return {"status":r.status,"body":body.decode(),"headers":dict(r.headers),"response_sha256":hashlib.sha256(body).hexdigest()}
            except urllib.error.HTTPError as e:
                body=e.read(); return {"status":e.code,"body":body.decode(),"headers":dict(e.headers),"response_sha256":hashlib.sha256(body).hexdigest()}
        try:
            decision=proxy_forward_transaction(DB,TASK,fence["workerId"],fence["token"],fence["epoch"],fence["idempotencyKey"],int(time.time()*1000),str(rid),upstream)
            if decision["status"]=="REJECTED":
                self.send_json(403,rpc_error(rid,-32003,decision["reason"])); return
            response=decision["response"]
            try: obj=json.loads(response["body"])
            except Exception: obj={"upstream_non_json":response["body"]}
            self.send_json(response["status"],obj)
        except Exception as exc:
            self.send_json(502,rpc_error(rid,-32004,"EIS_PROXY_UPSTREAM_ERROR: "+str(exc)))
    def forward(self,raw):
        version=self.headers.get("MCP-Protocol-Version","2025-06-18")
        req=urllib.request.Request(UPSTREAM,data=raw,headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream","MCP-Protocol-Version":version},method="POST")
        try:
            with urllib.request.urlopen(req,timeout=15) as r:
                body=r.read()
                if r.status==202 and not body:
                    self.send_response(202); self.send_header("Content-Length","0"); self.end_headers(); return
                self.send_json(r.status,json.loads(body))
        except urllib.error.HTTPError as e:
            body=e.read()
            if e.code==202 and not body:
                self.send_response(202); self.send_header("Content-Length","0"); self.end_headers(); return
            try: obj=json.loads(body)
            except Exception: obj={"upstream_error":body.decode(errors="replace")}
            self.send_json(e.code,obj)
server=ThreadingHTTPServer(("127.0.0.1",PORT),Handler)
print(json.dumps({"listening":PORT,"service":"EIS-G58-WoodLedger-Fence-Proxy","upstream":UPSTREAM,"ledger":DB}),flush=True)
server.serve_forever()
