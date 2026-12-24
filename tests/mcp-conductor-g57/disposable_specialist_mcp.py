#!/usr/bin/env python3
"""Disposable specialist MCP service with real SQLite create/update/delete side effects."""
import json, os, sqlite3, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
DB=os.environ["EIS_G57_SERVICE_DB"]
PORT=int(os.environ.get("EIS_G57_SERVICE_PORT","3237"))
LOG=os.environ.get("EIS_G57_SERVICE_LOG","g57-service.jsonl")
def connect():
    c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE TABLE IF NOT EXISTS test_objects(
      object_id TEXT PRIMARY KEY, value TEXT NOT NULL, revision INTEGER NOT NULL,
      created_at_ms INTEGER NOT NULL, updated_at_ms INTEGER NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS side_effects(
      event_id INTEGER PRIMARY KEY AUTOINCREMENT, operation TEXT NOT NULL,
      object_id TEXT NOT NULL, value TEXT, revision INTEGER, at_ms INTEGER NOT NULL)""")
    c.commit(); return c
def log(event):
    with open(LOG,"a",encoding="utf-8") as f: f.write(json.dumps(event,sort_keys=True)+"\n")
def result(rid,value):
    return {"jsonrpc":"2.0","id":rid,"result":{"content":[{"type":"text","text":json.dumps(value,sort_keys=True)}],"structuredContent":value}}
def error(rid,code,message):
    return {"jsonrpc":"2.0","id":rid,"error":{"code":code,"message":message}}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,obj,status=200):
        raw=json.dumps(obj,separators=(",",":")).encode()
        self.send_response(status); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_POST(self):
        try: msg=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))))
        except Exception: self.send({"error":"invalid JSON"},400); return
        rid=msg.get("id"); method=msg.get("method"); params=msg.get("params") or {}
        if method=="initialize":
            self.send({"jsonrpc":"2.0","id":rid,"result":{"protocolVersion":"2025-03-26","capabilities":{"tools":{}},"serverInfo":{"name":"EIS-G57-Disposable-Specialist","version":"0.1.0"}}}); return
        if method=="notifications/initialized":
            self.send_response(202); self.end_headers(); return
        if method=="tools/list":
            tools=[
              {"name":"create_test_object","description":"Create one disposable test object","inputSchema":{"type":"object","properties":{"object_id":{"type":"string"},"value":{"type":"string"}},"required":["object_id","value"]}},
              {"name":"update_test_object","description":"Update a disposable test object's value","inputSchema":{"type":"object","properties":{"object_id":{"type":"string"},"value":{"type":"string"}},"required":["object_id","value"]}},
              {"name":"get_test_object","description":"Read a disposable test object","inputSchema":{"type":"object","properties":{"object_id":{"type":"string"}},"required":["object_id"]}},
              {"name":"delete_test_object","description":"Delete a disposable test object","inputSchema":{"type":"object","properties":{"object_id":{"type":"string"}},"required":["object_id"]}}
            ]
            self.send({"jsonrpc":"2.0","id":rid,"result":{"tools":tools}}); return
        if method!="tools/call": self.send(error(rid,-32601,"method not found")); return
        name=params.get("name"); args=params.get("arguments") or {}; oid=args.get("object_id"); now=int(time.time()*1000)
        if not oid or name not in {"create_test_object","update_test_object","get_test_object","delete_test_object"}:
            self.send(error(rid,-32602,"invalid tool or object_id")); return
        db=connect()
        try:
            if name=="create_test_object":
                try:
                    db.execute("INSERT INTO test_objects VALUES(?,?,1,?,?)",(oid,args["value"],now,now))
                    db.execute("INSERT INTO side_effects(operation,object_id,value,revision,at_ms) VALUES('CREATE',?,?,1,?)",(oid,args["value"],now)); db.commit()
                    value={"created":True,"object_id":oid,"value":args["value"],"revision":1}
                except sqlite3.IntegrityError: db.rollback(); self.send(error(rid,-32010,"OBJECT_ALREADY_EXISTS")); return
            elif name=="update_test_object":
                cur=db.execute("UPDATE test_objects SET value=?,revision=revision+1,updated_at_ms=? WHERE object_id=?",(args["value"],now,oid))
                if cur.rowcount!=1: db.rollback(); self.send(error(rid,-32011,"OBJECT_NOT_FOUND")); return
                row=db.execute("SELECT * FROM test_objects WHERE object_id=?",(oid,)).fetchone()
                db.execute("INSERT INTO side_effects(operation,object_id,value,revision,at_ms) VALUES('UPDATE',?,?,?,?)",(oid,row["value"],row["revision"],now)); db.commit()
                value={"updated":True,"object_id":oid,"value":row["value"],"revision":row["revision"]}
            elif name=="get_test_object":
                row=db.execute("SELECT * FROM test_objects WHERE object_id=?",(oid,)).fetchone()
                if not row: self.send(error(rid,-32011,"OBJECT_NOT_FOUND")); return
                value=dict(row)
            else:
                row=db.execute("SELECT * FROM test_objects WHERE object_id=?",(oid,)).fetchone()
                if not row: self.send(error(rid,-32011,"OBJECT_NOT_FOUND")); return
                db.execute("DELETE FROM test_objects WHERE object_id=?",(oid,))
                db.execute("INSERT INTO side_effects(operation,object_id,value,revision,at_ms) VALUES('DELETE',?,?,?,?)",(oid,row["value"],row["revision"],now)); db.commit()
                value={"deleted":True,"object_id":oid}
            log({"operation":name,"object_id":oid,"result":value,"at_ms":now})
            self.send(result(rid,value))
        finally: db.close()
server=ThreadingHTTPServer(("127.0.0.1",PORT),Handler)
print(json.dumps({"listening":PORT,"service":"EIS-G57-Disposable-Specialist","database":DB}),flush=True)
server.serve_forever()
