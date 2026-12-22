"""Append-only, hash-chained local SQLite ledger for public Wood events.

The chain is tamper-evident for ordinary accidental edits; it is not a signed
or externally anchored custody mechanism.
"""
from __future__ import annotations
import hashlib, json, sqlite3
from pathlib import Path
from typing import Any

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
              event_id INTEGER PRIMARY KEY AUTOINCREMENT,
              event_type TEXT NOT NULL,
              subject_id TEXT NOT NULL,
              payload_json TEXT NOT NULL,
              payload_sha256 TEXT NOT NULL,
              previous_event_sha256 TEXT NOT NULL,
              event_sha256 TEXT NOT NULL UNIQUE
            );
            CREATE TRIGGER IF NOT EXISTS events_no_update
            BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'append-only ledger'); END;
            CREATE TRIGGER IF NOT EXISTS events_no_delete
            BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'append-only ledger'); END;
            """)

    def _connect(self):
        db = sqlite3.connect(self.database, timeout=30)
        db.row_factory = sqlite3.Row
        return db

    @staticmethod
    def _event_hash(event_id: int, event_type: str, subject_id: str,
                    payload_sha256: str, previous_event_sha256: str) -> str:
        return sha256_text(canonical_json({
            "event_id": event_id, "event_type": event_type, "subject_id": subject_id,
            "payload_sha256": payload_sha256, "previous_event_sha256": previous_event_sha256
        }))

    def append(self, event_type: str, subject_id: str, payload: dict[str, Any]) -> str:
        raw = canonical_json(payload)
        payload_hash = sha256_text(raw)
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute("SELECT event_sha256 FROM events ORDER BY event_id DESC LIMIT 1").fetchone()
            previous = prior["event_sha256"] if prior else GENESIS
            cursor = db.execute(
                "INSERT INTO events(event_type,subject_id,payload_json,payload_sha256,previous_event_sha256,event_sha256) "
                "VALUES(?,?,?,?,?,?)",
                (event_type, subject_id, raw, payload_hash, previous, "PENDING")
            )
            event_id = cursor.lastrowid
            event_hash = self._event_hash(event_id, event_type, subject_id, payload_hash, previous)
            db.execute("UPDATE events SET event_sha256=? WHERE event_id=?", (event_hash, event_id))
        return event_hash

    def record_task_snapshot(self, task_id: str, payload: dict[str, Any]) -> str:
        return self.append("TASK_SNAPSHOT_ACCEPTED", task_id, payload)

    def record_worker_result(self, lowering_id: str, result: dict[str, Any]) -> str:
        return self.append("UNTRUSTED_WORKER_RESULT", lowering_id, result)

    def record_machine_verdict(self, record: dict[str, Any]) -> str:
        if record.get("verdict") not in {"ACCEPT", "REJECT", "INCONCLUSIVE"}:
            raise ValueError("invalid Conductor machine verdict")
        return self.append("CONDUCTOR_MACHINE_VERDICT", str(record.get("lowering_id", "")), record)

    def events(self, subject_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute("SELECT * FROM events ORDER BY event_id").fetchall()
        result = [{
            "event_id": r["event_id"], "event_type": r["event_type"], "subject_id": r["subject_id"],
            "payload": json.loads(r["payload_json"]), "payload_sha256": r["payload_sha256"],
            "previous_event_sha256": r["previous_event_sha256"], "event_sha256": r["event_sha256"]
        } for r in rows]
        return [x for x in result if subject_id is None or x["subject_id"] == subject_id]

    def verify_chain(self) -> dict[str, Any]:
        rows = self.events()
        previous = GENESIS
        for row in rows:
            if row["previous_event_sha256"] != previous:
                return {"valid": False, "failed_event_id": row["event_id"], "reason": "PREVIOUS_HASH_MISMATCH"}
            actual_payload = sha256_text(canonical_json(row["payload"]))
            if actual_payload != row["payload_sha256"]:
                return {"valid": False, "failed_event_id": row["event_id"], "reason": "PAYLOAD_HASH_MISMATCH"}
            expected = self._event_hash(row["event_id"], row["event_type"], row["subject_id"],
                                        row["payload_sha256"], previous)
            if expected != row["event_sha256"]:
                return {"valid": False, "failed_event_id": row["event_id"], "reason": "EVENT_HASH_MISMATCH"}
            previous = row["event_sha256"]
        return {"valid": True, "event_count": len(rows), "head_sha256": previous}
