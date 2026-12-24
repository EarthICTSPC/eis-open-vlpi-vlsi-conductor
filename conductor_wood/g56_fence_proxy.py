#!/usr/bin/env python3
"""G5.6 EIS fence proxy. All specialist tools/call requests pass this boundary."""
from __future__ import annotations
import hashlib, json, os, sqlite3, sys, time, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"conductor_wood"))
from ledger import WoodLedger
from leases import proxy_forward_transaction

DB=os.environ["EIS_G56_DB"]
TASK=os.environ.get("EIS_G56_TASK","EIS-MCP-G56-AWS-KNOWLEDGE-001")\nATTEMPT=os.environ.get("EIS_G56_ATTEMPT","g56-attempt-001")\nIDEMPOTENCY_KEY=os.environ.get("EIS_G56_IDEMPOTENCY_KEY","g56-readonly-search-001")
UPSTREAM=os.environ.get("EIS_G56_UPSTREAM","https://knowledge-mcp.global.api.aws")
PORT=int(os.environ.get("EIS_G56_PROXY_PORT","3226"))
DELAY_MS=int(os.environ.get("EIS_G56_DELAY_A_MS","1800"))
LOG_PATH=os.environ.get("EIS_G56_PROXY_LOG","g56-proxy.jsonl")
ledger=WoodLedger(DB)

def rpc_error(request_id, code, message):
    return {"jsonrpc":"2.0","id":request_id,"error":{"code":code,"message":message}}

class Handler(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(self,*args): pass
    def send_json(self,status,obj,headers=None):
        raw=json.dumps(obj,separators=(",",":")).encode()
        self.send_response(status); self.send_header("Content-Type","application/json")
        for k,v in (headers or {}).items(): self.send_header(k,v)
        self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_POST(self):
        raw=self.rfile.read(int(self.headers.get("Content-Length","0")))
        try: msg=json.loads(raw)
        except Exception: self.send_json(400,{"error":"invalid JSON"}); return
        method=msg.get("method",""); params=msg.get("params") or {}; rid=msg.get("id")
        if method!="tools/call":
            self.forward_unfenced(raw,msg); return
        meta=params.get("_meta") or {}
        fence=meta.get("com.earthictspc/eisFence") or {}
        required=("taskId","attemptId","workerId","token","epoch","idempotencyKey")
        if any(k not in fence for k in required):
            ledger.append("EIS_FENCE_PROXY_REJECTED",TASK,{"task_id":TASK,"request_id":rid,"decision":"REJECT","reason":"FENCE_METADATA_MISSING","method":method})
            self.send_json(403,rpc_error(rid,-32003,"EIS_FENCE_METADATA_MISSING")); return
        if fence["taskId"]!=TASK or fence["attemptId"]!=ATTEMPT or fence["idempotencyKey"]!=IDEMPOTENCY_KEY or not isinstance(fence["token"],int) or not isinstance(fence["epoch"],int) or fence["epoch"]!=fence["token"]:
            ledger.append("EIS_FENCE_PROXY_REJECTED",TASK,{"task_id":TASK,"request_id":rid,"decision":"REJECT","reason":"FENCE_METADATA_INVALID","fence":fence})
            self.send_json(403,rpc_error(rid,-32003,"EIS_FENCE_METADATA_INVALID")); return
        if fence["workerId"]=="worker-A":
            with open(LOG_PATH,"a",encoding="utf-8") as log: log.write(json.dumps({"event":"REQUEST_HELD_BEFORE_AUTHORIZATION","worker":fence["workerId"],"token":fence["token"]})+"\n")
            # Wait for a newer fencing token to be durably installed before revalidating A.
            deadline=time.monotonic()+DELAY_MS/1000
            takeover=False
            while time.monotonic()<deadline:
                check=sqlite3.connect(DB,timeout=5)
                try:
                    row=check.execute("SELECT fencing_token FROM lease_state WHERE task_id=?",(TASK,)).fetchone()
                    takeover=bool(row and row[0]>fence["token"])
                finally: check.close()
                if takeover: break
                time.sleep(0.05)
            if not takeover:
                self.send_json(504,rpc_error(rid,-32005,"FENCE_TAKEOVER_NOT_OBSERVED")); return
        def upstream():
            headers={k:v for k,v in self.headers.items() if k.lower() not in {"host","content-length","connection"}}
            req=urllib.request.Request(UPSTREAM,data=raw,headers=headers,method="POST")
            try:
                with urllib.request.urlopen(req,timeout=30) as response:
                    body=response.read()
                    return {"status":response.status,"body":body.decode("utf-8","replace"),
                            "headers":dict(response.headers),"response_sha256":hashlib.sha256(body).hexdigest()}
            except urllib.error.HTTPError as e:
                body=e.read()
                return {"status":e.code,"body":body.decode("utf-8","replace"),
                        "headers":dict(e.headers),"response_sha256":hashlib.sha256(body).hexdigest()}
        try:
            decision=proxy_forward_transaction(DB,TASK,fence["workerId"],fence["token"],fence["epoch"],fence["idempotencyKey"],int(time.time()*1000),str(rid),upstream)
            if decision["status"]=="REJECTED":
                self.send_json(403,rpc_error(rid,-32003,decision["reason"])); return
            response=decision["response"]
            # Preserve MCP session and content type required by the independent peer.
            h=response.get("headers",{})
            out_headers={}
            for k,v in h.items():
                if k.lower() in {"mcp-session-id","content-type"}: out_headers[k]=v
            body=response["body"].encode()
            self.send_response(response["status"])
            for k,v in out_headers.items(): self.send_header(k,v)
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        except Exception as e:
            self.send_json(502,rpc_error(rid,-32004,"EIS_PROXY_UPSTREAM_ERROR: "+str(e)))
    def forward_unfenced(self,raw,msg):
        headers={k:v for k,v in self.headers.items() if k.lower() not in {"host","content-length","connection"}}
        req=urllib.request.Request(UPSTREAM,data=raw,headers=headers,method="POST")
        try:
            with urllib.request.urlopen(req,timeout=30) as r:
                body=r.read(); self.send_response(r.status)
                for k,v in r.headers.items():
                    if k.lower() in {"mcp-session-id","content-type"}: self.send_header(k,v)
                self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        except urllib.error.HTTPError as e:
            body=e.read(); self.send_response(e.code)
            for k,v in e.headers.items():
                if k.lower() in {"mcp-session-id","content-type"}: self.send_header(k,v)
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)

server=ThreadingHTTPServer(("127.0.0.1",PORT),Handler)
print(json.dumps({"listening":PORT,"upstream":UPSTREAM,"task":TASK}),flush=True)
server.serve_forever()
