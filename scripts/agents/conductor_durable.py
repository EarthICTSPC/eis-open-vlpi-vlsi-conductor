"""SQLite-backed durable single-host EIS Conductor foundation.

SQLite WAL + transactions provide crash recovery and multi-process serialization
on one host. This module does NOT claim multi-host consensus or exactly-once
execution of arbitrary external side effects.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path
from typing import Any


class ConductorError(RuntimeError):
    pass


class DurableConductor:
    def __init__(self, database: str | Path, busy_timeout_ms: int = 10000):
        self.database = str(database)
        self.busy_timeout_ms = busy_timeout_ms
        if self.database != ":memory:":
            Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    max_concurrency INTEGER NOT NULL CHECK(max_concurrency > 0),
                    state TEXT NOT NULL DEFAULT 'READY',
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS attempts (
                    task_id TEXT NOT NULL REFERENCES tasks(task_id),
                    attempt_id TEXT NOT NULL,
                    worker_id TEXT NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('RUNNING','RESULT_RECEIVED')),
                    leased_at REAL NOT NULL,
                    PRIMARY KEY(task_id, attempt_id)
                );
                CREATE TABLE IF NOT EXISTS results (
                    task_id TEXT NOT NULL,
                    attempt_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    payload_sha256 TEXT NOT NULL,
                    received_at REAL NOT NULL,
                    PRIMARY KEY(task_id, attempt_id),
                    FOREIGN KEY(task_id, attempt_id) REFERENCES attempts(task_id, attempt_id)
                );
                CREATE TABLE IF NOT EXISTS decisions (
                    task_id TEXT PRIMARY KEY REFERENCES tasks(task_id),
                    attempt_id TEXT NOT NULL,
                    evaluator_id TEXT NOT NULL,
                    decision TEXT NOT NULL CHECK(decision IN ('ACCEPT','REJECT')),
                    decided_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS side_effects (
                    idempotency_key TEXT PRIMARY KEY,
                    request_sha256 TEXT NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('CLAIMED','COMPLETED')),
                    claimed_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    attempt_id TEXT,
                    event_type TEXT NOT NULL,
                    event_json TEXT NOT NULL,
                    occurred_at REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS events_task_order ON events(task_id, event_id);
                CREATE TRIGGER IF NOT EXISTS events_no_update
                BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
                CREATE TRIGGER IF NOT EXISTS events_no_delete
                BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
            """)
            db.execute(f"PRAGMA busy_timeout={int(busy_timeout_ms)}")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=self.busy_timeout_ms / 1000,
                             isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute(f"PRAGMA busy_timeout={int(self.busy_timeout_ms)}")
        return db

    @staticmethod
    def _event(db: sqlite3.Connection, task_id: str, event_type: str,
               payload: dict[str, Any], attempt_id: str | None = None) -> None:
        db.execute(
            "INSERT INTO events(task_id,attempt_id,event_type,event_json,occurred_at) VALUES(?,?,?,?,?)",
            (task_id, attempt_id, event_type,
             json.dumps(payload, sort_keys=True, separators=(",", ":")), time.time())
        )

    def create_task(self, task_id: str, max_concurrency: int) -> None:
        if not task_id or max_concurrency < 1:
            raise ConductorError("invalid task identity or concurrency")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                db.execute("INSERT INTO tasks(task_id,max_concurrency,created_at) VALUES(?,?,?)",
                           (task_id, max_concurrency, time.time()))
                self._event(db, task_id, "TASK_CREATED", {"max_concurrency": max_concurrency})
                db.commit()
            except Exception:
                db.rollback()
                raise

    def lease_attempt(self, task_id: str, attempt_id: str, worker_id: str) -> None:
        if not attempt_id or not worker_id:
            raise ConductorError("attempt_id and worker_id are required")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                task = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
                if task is None:
                    raise ConductorError("unknown task")
                if task["state"] in ("ACCEPTED", "REJECTED"):
                    raise ConductorError("task is resolved")
                active = db.execute(
                    "SELECT COUNT(*) AS n FROM attempts WHERE task_id=? AND state='RUNNING'",
                    (task_id,)
                ).fetchone()["n"]
                if active >= task["max_concurrency"]:
                    raise ConductorError("concurrency budget exhausted")
                db.execute(
                    "INSERT INTO attempts(task_id,attempt_id,worker_id,state,leased_at) VALUES(?,?,?,'RUNNING',?)",
                    (task_id, attempt_id, worker_id, time.time())
                )
                self._event(db, task_id, "ATTEMPT_LEASED",
                            {"worker_id": worker_id}, attempt_id)
                db.commit()
            except Exception:
                db.rollback()
                raise

    def record_result(self, task_id: str, attempt_id: str, result: dict[str, Any]) -> str:
        payload = json.dumps(result, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(payload.encode()).hexdigest()
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                prior = db.execute(
                    "SELECT payload_sha256 FROM results WHERE task_id=? AND attempt_id=?",
                    (task_id, attempt_id)
                ).fetchone()
                if prior:
                    if prior["payload_sha256"] == digest:
                        db.commit()
                        return "DUPLICATE_NOOP"
                    raise ConductorError("conflicting duplicate result")
                attempt = db.execute(
                    "SELECT state FROM attempts WHERE task_id=? AND attempt_id=?",
                    (task_id, attempt_id)
                ).fetchone()
                if attempt is None or attempt["state"] != "RUNNING":
                    raise ConductorError("result from unleased or closed attempt")
                db.execute(
                    "INSERT INTO results(task_id,attempt_id,payload_json,payload_sha256,received_at) VALUES(?,?,?,?,?)",
                    (task_id, attempt_id, payload, digest, time.time())
                )
                db.execute(
                    "UPDATE attempts SET state='RESULT_RECEIVED' WHERE task_id=? AND attempt_id=?",
                    (task_id, attempt_id)
                )
                self._event(db, task_id, "RESULT_RECORDED",
                            {"payload_sha256": digest, "worker_status": result.get("status")},
                            attempt_id)
                db.commit()
                return "RESULT_RECORDED"
            except Exception:
                db.rollback()
                raise

    def decide(self, task_id: str, attempt_id: str, evaluator_id: str, passed: bool) -> str:
        if not evaluator_id.strip():
            raise ConductorError("evaluator_id required")
        decision = "ACCEPT" if passed else "REJECT"
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                exists = db.execute(
                    "SELECT 1 FROM results WHERE task_id=? AND attempt_id=?",
                    (task_id, attempt_id)
                ).fetchone()
                if not exists:
                    raise ConductorError("cannot decide an unrecorded result")
                prior = db.execute("SELECT * FROM decisions WHERE task_id=?", (task_id,)).fetchone()
                if prior:
                    if (prior["attempt_id"], prior["evaluator_id"], prior["decision"]) == (attempt_id, evaluator_id, decision):
                        db.commit()
                        return "DUPLICATE_NOOP"
                    raise ConductorError("conflicting acceptance decision")
                db.execute(
                    "INSERT INTO decisions(task_id,attempt_id,evaluator_id,decision,decided_at) VALUES(?,?,?,?,?)",
                    (task_id, attempt_id, evaluator_id, decision, time.time())
                )
                db.execute("UPDATE tasks SET state=? WHERE task_id=?",
                           ("ACCEPTED" if passed else "REJECTED", task_id))
                self._event(db, task_id, "ACCEPTANCE_DECIDED",
                            {"evaluator_id": evaluator_id, "decision": decision}, attempt_id)
                db.commit()
                return decision
            except Exception:
                db.rollback()
                raise

    def claim_side_effect(self, idempotency_key: str, request: dict[str, Any]) -> bool:
        request_json = json.dumps(request, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(request_json.encode()).hexdigest()
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                prior = db.execute(
                    "SELECT request_sha256 FROM side_effects WHERE idempotency_key=?",
                    (idempotency_key,)
                ).fetchone()
                if prior:
                    if prior["request_sha256"] != digest:
                        raise ConductorError("idempotency key reused for different request")
                    db.commit()
                    return False
                db.execute(
                    "INSERT INTO side_effects(idempotency_key,request_sha256,state,claimed_at) VALUES(?,?, 'CLAIMED',?)",
                    (idempotency_key, digest, time.time())
                )
                db.commit()
                return True
            except Exception:
                db.rollback()
                raise

    def complete_side_effect(self, idempotency_key: str) -> None:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                changed = db.execute(
                    "UPDATE side_effects SET state='COMPLETED' WHERE idempotency_key=? AND state='CLAIMED'",
                    (idempotency_key,)
                ).rowcount
                if changed != 1:
                    raise ConductorError("side effect is not claimable or already completed")
                db.commit()
            except Exception:
                db.rollback()
                raise

    def snapshot(self, task_id: str) -> dict[str, Any]:
        with self._connect() as db:
            task = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
            if task is None:
                raise ConductorError("unknown task")
            events = db.execute(
                "SELECT event_id,event_type,event_json FROM events WHERE task_id=? ORDER BY event_id",
                (task_id,)
            ).fetchall()
            attempts = db.execute(
                "SELECT attempt_id,worker_id,state FROM attempts WHERE task_id=? ORDER BY attempt_id",
                (task_id,)
            ).fetchall()
            decision = db.execute("SELECT * FROM decisions WHERE task_id=?", (task_id,)).fetchone()
            return {
                "task_id": task_id,
                "state": task["state"],
                "max_concurrency": task["max_concurrency"],
                "attempts": [dict(row) for row in attempts],
                "decision": dict(decision) if decision else None,
                "events": [{"event_id": row["event_id"], "event_type": row["event_type"],
                            "payload": json.loads(row["event_json"])} for row in events]
            }
