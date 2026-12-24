#!/usr/bin/env python3
"""Hold one worker request until the scenario explicitly releases it."""
import json,os,time,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
TARGET=os.environ.get("EIS_G56_TARGET","http://127.0.0.1:3236/mcp");LOG=os.environ["EIS_G56_RELAY_LOG"];RELEASE=os.environ["EIS_G56_RELEASE_FILE"]
def log(x):
 with open(LOG,"a") as f:f.write(json.dumps(x,sort_keys=True)+"\n")
class H(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_POST(self):
  raw=self.rfile.read(int(self.headers.get("Content-Length","0")));m=json.loads(raw);meta=(m.get("params") or {}).get("_meta") or {}
  log({"event":"HELD","worker":meta.get("eis.worker.id"),"token":meta.get("eis.fence.token"),"tool":(m.get("params") or {}).get("name")})
  end=time.time()+30
  while not os.path.exists(RELEASE) and time.time()<end:time.sleep(.025)
  try:
   req=urllib.request.Request(TARGET,data=raw,method="POST",headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream","MCP-Protocol-Version":"2025-11-25"})
   with urllib.request.urlopen(req,timeout=30) as r:body=r.read();status=r.status;headers=dict(r.headers.items())
   log({"event":"RELEASED_TO_FENCE_PROXY","worker":meta.get("eis.worker.id"),"token":meta.get("eis.fence.token"),"status":status})
   self.send_response(status)
   for h in ["Content-Type","X-Sondahub-Session"]:
    if h in headers:self.send_header(h,headers[h])
   self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
  except Exception as e:
   body=json.dumps({"error":str(e)}).encode();self.send_response(502);self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
print("G56_RELAY_READY",flush=True)\nThreadingHTTPServer(("127.0.0.1",3237),H).serve_forever()
