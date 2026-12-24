#!/usr/bin/env python3
"""EIS Async Task Demo 001: durable SQLite service-task IDs with polling retrieval.

This is a small standard-library prototype. It demonstrates an asynchronous
specialist-service interface, not MCP Tasks conformance, push notifications, or EIS acceptance.
"""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import hashlib
import json
import sqlite3
import threading
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class TaskStore:
    def __init__(self, path: str):
        self.path = path
        self._init_db()

    def connect(self):
        con = sqlite3.connect(self.path, timeout=10)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA foreign_keys=ON")
        return con

    @contextmanager
    def connection(self):
        con = self.connect()
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def _init_db(self):
        with self.connection() as con:
            con.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
              task_id TEXT PRIMARY KEY,
              idempotency_key TEXT NOT NULL UNIQUE,
              eis_task_id TEXT NOT NULL,
              operation TEXT NOT NULL,
              input_text TEXT NOT NULL,
              status TEXT NOT NULL CHECK(status IN ('queued','working','completed','failed')),
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              attempt_count INTEGER NOT NULL DEFAULT 0,
              result_json TEXT,
              error TEXT
            );
            CREATE TABLE IF NOT EXISTS task_events (
              sequence INTEGER PRIMARY KEY AUTOINCREMENT,
              task_id TEXT NOT NULL REFERENCES tasks(task_id),
              event_type TEXT NOT NULL,
              occurred_at TEXT NOT NULL,
              detail TEXT NOT NULL DEFAULT '{}'
            );
            CREATE INDEX IF NOT EXISTS idx_tasks_status_created ON tasks(status, created_at);
            """)

    def recover_interrupted(self):
        with self.connection() as con:
            rows = con.execute("SELECT task_id FROM tasks WHERE status='working'").fetchall()
            for row in rows:
                con.execute("UPDATE tasks SET status='queued', updated_at=? WHERE task_id=?", (now(), row['task_id']))
                con.execute("INSERT INTO task_events(task_id,event_type,occurred_at,detail) VALUES(?,?,?,?)",
                            (row['task_id'], 'RECOVERED_TO_QUEUE', now(), json.dumps({'reason':'service_restart'})))
            return len(rows)

    def submit(self, key: str, eis_task_id: str, operation: str, input_text: str):
        with self.connection() as con:
            existing = con.execute("SELECT * FROM tasks WHERE idempotency_key=?", (key,)).fetchone()
            if existing:
                if existing['eis_task_id'] != eis_task_id or existing['operation'] != operation or existing['input_text'] != input_text:
                    raise ValueError('idempotency_key_conflict')
                return dict(existing), False
            task_id = 'SVC-' + uuid.uuid4().hex
            stamp = now()
            con.execute("INSERT INTO tasks(task_id,idempotency_key,eis_task_id,operation,input_text,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)",
                        (task_id,key,eis_task_id,operation,input_text,'queued',stamp,stamp))
            con.execute("INSERT INTO task_events(task_id,event_type,occurred_at,detail) VALUES(?,?,?,?)",
                        (task_id,'SUBMITTED',stamp,'{}'))
            return dict(con.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()), True

    def claim(self):
        with self.connection() as con:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute("SELECT * FROM tasks WHERE status='queued' ORDER BY created_at, task_id LIMIT 1").fetchone()
            if not row:
                con.commit()
                return None
            stamp = now()
            con.execute("UPDATE tasks SET status='working',attempt_count=attempt_count+1,updated_at=? WHERE task_id=? AND status='queued'", (stamp,row['task_id']))
            con.execute("INSERT INTO task_events(task_id,event_type,occurred_at,detail) VALUES(?,?,?,?)",
                        (row['task_id'],'WORKING',stamp,json.dumps({'attempt':row['attempt_count']+1})))
            claimed = con.execute("SELECT * FROM tasks WHERE task_id=?", (row['task_id'],)).fetchone()
            con.commit()
            return dict(claimed)

    def complete(self, task_id, result):
        stamp=now()
        with self.connection() as con:
            con.execute("UPDATE tasks SET status='completed',result_json=?,updated_at=? WHERE task_id=? AND status='working'",
                        (json.dumps(result,sort_keys=True,separators=(',',':')),stamp,task_id))
            con.execute("INSERT INTO task_events(task_id,event_type,occurred_at,detail) VALUES(?,?,?,?)",
                        (task_id,'COMPLETED',stamp,'{}'))

    def fail(self, task_id, error):
        stamp=now()
        with self.connection() as con:
            con.execute("UPDATE tasks SET status='failed',error=?,updated_at=? WHERE task_id=? AND status='working'",(error,stamp,task_id))
            con.execute("INSERT INTO task_events(task_id,event_type,occurred_at,detail) VALUES(?,?,?,?)",(task_id,'FAILED',stamp,json.dumps({'error':error})))

    def get(self, task_id):
        with self.connection() as con:
            row=con.execute("SELECT * FROM tasks WHERE task_id=?",(task_id,)).fetchone()
            if not row: return None
            data=dict(row)
            data['service_task_id']=data.pop('task_id')
            data.pop('input_text',None); data.pop('idempotency_key',None)
            data['result']=json.loads(data.pop('result_json')) if data.get('result_json') else None
            return data

    def result(self, task_id):
        data=self.get(task_id)
        if not data: return None
        if data['status']!='completed': return {'status':data['status'],'result':None}
        return {'status':'completed','result':data['result']}

    def events(self, task_id):
        with self.connection() as con:
            return [dict(x) for x in con.execute("SELECT sequence,event_type,occurred_at,detail FROM task_events WHERE task_id=? ORDER BY sequence",(task_id,)).fetchall()]


class Worker(threading.Thread):
    def __init__(self, store: TaskStore, stop: threading.Event, delay_seconds=0.05):
        super().__init__(daemon=True)
        self.store=store; self.stop=stop; self.delay_seconds=delay_seconds
    def run(self):
        while not self.stop.is_set():
            task=self.store.claim()
            if task is None:
                self.stop.wait(0.03); continue
            try:
                if task['operation']!='sha256_text': raise ValueError('unsupported_operation')
                if self.delay_seconds: time.sleep(self.delay_seconds)
                raw=task['input_text'].encode('utf-8')
                self.store.complete(task['task_id'], {'sha256':hashlib.sha256(raw).hexdigest(),'input_bytes':len(raw)})
            except Exception as exc:
                self.store.fail(task['task_id'],str(exc))


class Service:
    def __init__(self, db_path, worker_delay=0.05):
        self.store=TaskStore(db_path)
        self.recovered=self.store.recover_interrupted()
        self.stop_event=threading.Event()
        self.worker=Worker(self.store,self.stop_event,worker_delay)
        self.worker.start()
    def close(self):
        self.stop_event.set(); self.worker.join(timeout=2)


class Handler(BaseHTTPRequestHandler):
    server_version='EIS-Async-Demo-001'
    def send_json(self, status, payload):
        body=json.dumps(payload,sort_keys=True).encode()
        self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        parts=[x for x in urlparse(self.path).path.split('/') if x]
        if self.path=='/health': return self.send_json(200,{'status':'ok','service':'EIS-ASYNC-DEMO-001','notification_mode':'polling'})
        if len(parts)==2 and parts[0]=='tasks':
            item=self.server.service.store.get(parts[1])
            return self.send_json(200,item) if item else self.send_json(404,{'error':'task_not_found'})
        if len(parts)==3 and parts[0]=='tasks' and parts[2]=='result':
            item=self.server.service.store.result(parts[1])
            if item is None: return self.send_json(404,{'error':'task_not_found'})
            return self.send_json(200,item) if item['status']=='completed' else self.send_json(409,item)
        if len(parts)==3 and parts[0]=='tasks' and parts[2]=='events':
            if self.server.service.store.get(parts[1]) is None: return self.send_json(404,{'error':'task_not_found'})
            return self.send_json(200,{'events':self.server.service.store.events(parts[1])})
        return self.send_json(404,{'error':'not_found'})
    def do_POST(self):
        if urlparse(self.path).path!='/tasks': return self.send_json(404,{'error':'not_found'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            body=json.loads(self.rfile.read(n))
            eis_task_id=body['eis_task_id']; key=body['idempotency_key']; op=body['operation']; value=body['input']
            if not isinstance(eis_task_id,str) or not eis_task_id or not isinstance(key,str) or not key or op!='sha256_text' or not isinstance(value,str): raise ValueError('invalid_task_request')
            task,created=self.server.service.store.submit(key,eis_task_id,op,value)
            sid=task['task_id']
            return self.send_json(202 if created else 200,{'eis_task_id':eis_task_id,'service_task_id':sid,'status':task['status'],'created':created,'status_url':f"/tasks/{sid}",'result_url':f"/tasks/{sid}/result"})
        except Exception as exc: return self.send_json(400,{'error':str(exc)})
    def log_message(self,*args): pass


def serve(host='127.0.0.1',port=8788,db='eis-async-demo.sqlite3',delay=0.05):
    service=Service(db,delay)
    httpd=ThreadingHTTPServer((host,port),Handler); httpd.service=service
    print(json.dumps({'service':'EIS-ASYNC-DEMO-001','address':f'http://{host}:{port}','recovered_interrupted_tasks':service.recovered}),flush=True)
    try: httpd.serve_forever()
    finally: httpd.server_close(); service.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8788); p.add_argument('--db',default='eis-async-demo.sqlite3'); p.add_argument('--worker-delay',type=float,default=0.05); a=p.parse_args(); serve(a.host,a.port,a.db,a.worker_delay)
