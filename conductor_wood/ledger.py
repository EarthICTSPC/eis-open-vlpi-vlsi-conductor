"""Append-only hash-chained local SQLite ledger for public Wood events."""
from __future__ import annotations
import hashlib, json, sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator
GENESIS = "0" * 64

def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

class WoodLedger:
    def __init__(self, database: str):
        if database != ":memory:": Path(database).parent.mkdir(parents=True, exist_ok=True)
        self.database = database
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS events(
              event_id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT NOT NULL,
              subject_id TEXT NOT NULL, payload_json TEXT NOT NULL, payload_sha256 TEXT NOT NULL,
              previous_event_sha256 TEXT NOT NULL, event_sha256 TEXT NOT NULL UNIQUE);
            CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events
              BEGIN SELECT RAISE(ABORT,'append-only ledger'); END;
            CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events
              BEGIN SELECT RAISE(ABORT,'append-only ledger'); END;
            """)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        db=sqlite3.connect(self.database, timeout=30)
        db.row_factory=sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _event_hash(event_id, event_type, subject_id, payload_sha256, previous_event_sha256):
        return sha256_text(canonical_json({"event_id":event_id,"event_type":event_type,
          "subject_id":subject_id,"payload_sha256":payload_sha256,
          "previous_event_sha256":previous_event_sha256}))

    def append(self, event_type: str, subject_id: str, payload: dict[str, Any]) -> str:
        raw=canonical_json(payload); ph=sha256_text(raw)
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            prior=db.execute("SELECT event_sha256 FROM events ORDER BY event_id DESC LIMIT 1").fetchone()
            previous=prior["event_sha256"] if prior else GENESIS
            eid=db.execute("SELECT COALESCE(MAX(event_id),0)+1 AS n FROM events").fetchone()["n"]
            eh=self._event_hash(eid,event_type,subject_id,ph,previous)
            db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?)",(eid,event_type,subject_id,raw,ph,previous,eh))
        return eh

    def record_task_snapshot(self, task_id, payload):
        return self.append("TASK_SNAPSHOT_ACCEPTED",task_id,payload)

    def record_worker_result(self, task_id, result):
        return self.append("UNTRUSTED_WORKER_RESULT",task_id,result)

    def record_machine_verdict(self, record):
        if record.get("verdict") not in {"ACCEPT","REJECT","INCONCLUSIVE"}:
            raise ValueError("invalid Conductor machine verdict")
        return self.append("CONDUCTOR_MACHINE_VERDICT",str(record.get("lowering_id","")),record)

    def record_lifecycle(self, task_id, state, **details):
        allowed={"TASK_ACCEPTED","TASK_EVALUATION_STARTED","TASK_COMPLETED","TASK_FAILED","TASK_RECONCILED"}
        if state not in allowed: raise ValueError("invalid task lifecycle state")
        return self.append(state,task_id,{"task_id":task_id,**details})

    def events(self, subject_id=None):
        with self._connect() as db: rows=db.execute("SELECT * FROM events ORDER BY event_id").fetchall()
        out=[{"event_id":r["event_id"],"event_type":r["event_type"],"subject_id":r["subject_id"],
          "payload":json.loads(r["payload_json"]),"payload_sha256":r["payload_sha256"],
          "previous_event_sha256":r["previous_event_sha256"],"event_sha256":r["event_sha256"]} for r in rows]
        return [x for x in out if subject_id is None or x["subject_id"]==subject_id]

    def task_events(self, task_id):
        return [
            event
            for event in self.events()
            if event["subject_id"] == task_id
            or event["payload"].get("task_id") == task_id
        ]

    def verify_chain(self):
        previous=GENESIS; rows=self.events()
        for row in rows:
            if row["previous_event_sha256"]!=previous:
                return {"valid":False,"failed_event_id":row["event_id"],"reason":"PREVIOUS_HASH_MISMATCH"}
            ph=sha256_text(canonical_json(row["payload"]))
            if ph!=row["payload_sha256"]:
                return {"valid":False,"failed_event_id":row["event_id"],"reason":"PAYLOAD_HASH_MISMATCH"}
            expected=self._event_hash(row["event_id"],row["event_type"],row["subject_id"],ph,previous)
            if expected!=row["event_sha256"]:
                return {"valid":False,"failed_event_id":row["event_id"],"reason":"EVENT_HASH_MISMATCH"}
            previous=row["event_sha256"]
        return {"valid":True,"event_count":len(rows),"head_sha256":previous}
