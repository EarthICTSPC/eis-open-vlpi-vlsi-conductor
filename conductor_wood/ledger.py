"""Append-only local SQLite event ledger for the open Wood reference loop."""
from __future__ import annotations
import hashlib, json, sqlite3
from pathlib import Path
from typing import Any

class WoodLedger:
    def __init__(self, database: str):
        if database != ":memory:": Path(database).parent.mkdir(parents=True, exist_ok=True)
        self.database = database
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS events(
              event_id INTEGER PRIMARY KEY AUTOINCREMENT,
              event_type TEXT NOT NULL,
              subject_id TEXT NOT NULL,
              payload_json TEXT NOT NULL,
              payload_sha256 TEXT NOT NULL
            );
            CREATE TRIGGER IF NOT EXISTS events_no_update
            BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'append-only ledger'); END;
            CREATE TRIGGER IF NOT EXISTS events_no_delete
            BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'append-only ledger'); END;
            """)
    def _connect(self):
        db=sqlite3.connect(self.database)
        db.row_factory=sqlite3.Row
        return db
    def append(self,event_type: str,subject_id: str,payload: dict[str,Any]) -> str:
        raw=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False)
        digest=hashlib.sha256(raw.encode()).hexdigest()
        with self._connect() as db:
            db.execute("INSERT INTO events(event_type,subject_id,payload_json,payload_sha256) VALUES(?,?,?,?)",(event_type,subject_id,raw,digest))
        return digest
    def record_worker_result(self,lowering_id: str,result: dict[str,Any]) -> str:
        return self.append("UNTRUSTED_WORKER_RESULT",lowering_id,result)
    def record_machine_verdict(self,record: dict[str,Any]) -> str:
        if record.get("verdict") not in {"ACCEPT","REJECT","INCONCLUSIVE"}:
            raise ValueError("invalid Conductor machine verdict")
        return self.append("CONDUCTOR_MACHINE_VERDICT",str(record.get("lowering_id","")),record)
    def events(self,subject_id: str | None = None) -> list[dict[str,Any]]:
        with self._connect() as db:
            rows=db.execute("SELECT event_id,event_type,subject_id,payload_json,payload_sha256 FROM events ORDER BY event_id").fetchall()
        result=[{"event_id":r["event_id"],"event_type":r["event_type"],"subject_id":r["subject_id"],"payload":json.loads(r["payload_json"]),"payload_sha256":r["payload_sha256"]} for r in rows]
        return [x for x in result if subject_id is None or x["subject_id"]==subject_id]
