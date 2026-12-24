"""G5.4 SQLite lease and fencing primitives for Conductor workers.

The lease is a local coordination primitive. A downstream receiver must enforce
the fencing token for stale-worker exclusion across the external side-effect
boundary; a local preflight check alone cannot fence an in-flight network call.
"""
from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Any
from ledger import GENESIS, WoodLedger, canonical_json, sha256_text

def _connect(database: str) -> sqlite3.Connection:
    db = sqlite3.connect(database, timeout=30, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA busy_timeout=30000")
    return db

def _append_in_transaction(db, event_type, task_id, payload):
    raw = canonical_json(payload)
    payload_hash = sha256_text(raw)
    prior = db.execute("SELECT event_sha256 FROM events ORDER BY event_id DESC LIMIT 1").fetchone()
    previous = prior["event_sha256"] if prior else GENESIS
    event_id = db.execute("SELECT COALESCE(MAX(event_id),0)+1 AS n FROM events").fetchone()["n"]
    event_hash = WoodLedger._event_hash(event_id, event_type, task_id, payload_hash, previous)
    db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?)",
               (event_id, event_type, task_id, raw, payload_hash, previous, event_hash))
    return event_hash

def _init(database):
    if database != ":memory:":
        Path(database).parent.mkdir(parents=True, exist_ok=True)
    WoodLedger(database)  # Ensure the append-only event table exists before atomic lease events.
    db = _connect(database)
    try:
        db.executescript("""
          CREATE TABLE IF NOT EXISTS lease_counters(
            task_id TEXT PRIMARY KEY, last_token INTEGER NOT NULL);
          CREATE TABLE IF NOT EXISTS lease_state(
            task_id TEXT PRIMARY KEY, owner TEXT NOT NULL,
            fencing_token INTEGER NOT NULL, expires_at_ms INTEGER NOT NULL);
          CREATE TABLE IF NOT EXISTS fenced_remote_tasks(
            task_id TEXT PRIMARY KEY, idempotency_key TEXT NOT NULL UNIQUE,
            remote_task_id TEXT NOT NULL UNIQUE, fencing_token INTEGER NOT NULL);
        """)
    finally:
        db.close()

def acquire_lease(database, task_id, worker_id, now_ms, ttl_ms):
    if not task_id or not worker_id or ttl_ms <= 0:
        raise ValueError("task, worker and positive TTL are required")
    _init(database); db = _connect(database)
    try:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM lease_state WHERE task_id=?", (task_id,)).fetchone()
        if row and row["expires_at_ms"] > now_ms:
            db.rollback()
            return {"status":"LEASE_HELD","owner":row["owner"],
                    "fencing_token":row["fencing_token"],"expires_at_ms":row["expires_at_ms"]}
        counter = db.execute("SELECT last_token FROM lease_counters WHERE task_id=?", (task_id,)).fetchone()
        token = (counter["last_token"] if counter else 0) + 1
        db.execute("INSERT INTO lease_counters VALUES(?,?) ON CONFLICT(task_id) DO UPDATE SET last_token=excluded.last_token",
                   (task_id, token))
        expires = now_ms + ttl_ms
        db.execute("INSERT INTO lease_state VALUES(?,?,?,?) ON CONFLICT(task_id) DO UPDATE SET owner=excluded.owner,fencing_token=excluded.fencing_token,expires_at_ms=excluded.expires_at_ms",
                   (task_id, worker_id, token, expires))
        _append_in_transaction(db, "TASK_LEASE_ACQUIRED", task_id, {
            "task_id":task_id,"worker_id":worker_id,"fencing_token":token,
            "acquired_at_ms":now_ms,"expires_at_ms":expires})
        db.commit()
        return {"status":"ACQUIRED","owner":worker_id,"fencing_token":token,"expires_at_ms":expires}
    except Exception:
        db.rollback(); raise
    finally:
        db.close()

def renew_lease(database, task_id, worker_id, fencing_token, now_ms, ttl_ms):
    if ttl_ms <= 0: raise ValueError("positive TTL is required")
    _init(database); db = _connect(database)
    try:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM lease_state WHERE task_id=?", (task_id,)).fetchone()
        if not row or row["owner"] != worker_id or row["fencing_token"] != fencing_token or row["expires_at_ms"] <= now_ms:
            db.rollback(); return {"status":"REJECTED","reason":"LEASE_NOT_CURRENT"}
        expires = now_ms + ttl_ms
        db.execute("UPDATE lease_state SET expires_at_ms=? WHERE task_id=?", (expires, task_id))
        _append_in_transaction(db, "TASK_LEASE_RENEWED", task_id, {
            "task_id":task_id,"worker_id":worker_id,"fencing_token":fencing_token,
            "renewed_at_ms":now_ms,"expires_at_ms":expires})
        db.commit()
        return {"status":"RENEWED","fencing_token":fencing_token,"expires_at_ms":expires}
    except Exception:
        db.rollback(); raise
    finally:
        db.close()

def release_lease(database, task_id, worker_id, fencing_token, now_ms):
    _init(database); db = _connect(database)
    try:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM lease_state WHERE task_id=?", (task_id,)).fetchone()
        if not row or row["owner"] != worker_id or row["fencing_token"] != fencing_token or row["expires_at_ms"] <= now_ms:
            db.rollback(); return {"status":"REJECTED","reason":"LEASE_NOT_CURRENT"}
        db.execute("DELETE FROM lease_state WHERE task_id=?", (task_id,))
        _append_in_transaction(db, "TASK_LEASE_RELEASED", task_id, {
            "task_id":task_id,"worker_id":worker_id,"fencing_token":fencing_token,"released_at_ms":now_ms})
        db.commit()
        return {"status":"RELEASED","fencing_token":fencing_token}
    except Exception:
        db.rollback(); raise
    finally:
        db.close()

def fenced_remote_create(database, task_id, worker_id, fencing_token, idempotency_key, now_ms):
    """Synthetic receiver atomically enforces the fence and idempotency key."""
    _init(database); db = _connect(database)
    try:
        db.execute("BEGIN IMMEDIATE")
        lease = db.execute("SELECT * FROM lease_state WHERE task_id=?", (task_id,)).fetchone()
        if not lease or lease["owner"] != worker_id or lease["fencing_token"] != fencing_token or lease["expires_at_ms"] <= now_ms:
            db.rollback(); return {"status":"REJECTED","reason":"STALE_OR_EXPIRED_FENCING_TOKEN"}
        existing = db.execute("SELECT * FROM fenced_remote_tasks WHERE task_id=?", (task_id,)).fetchone()
        if existing:
            if existing["idempotency_key"] != idempotency_key:
                db.rollback(); return {"status":"REJECTED","reason":"IDEMPOTENCY_KEY_CONFLICT"}
            db.commit()
            return {"status":"DEDUPLICATED","remote_task_id":existing["remote_task_id"],
                    "original_fencing_token":existing["fencing_token"]}
        remote_id = "synthetic-" + sha256_text(task_id + ":" + idempotency_key)[:24]
        db.execute("INSERT INTO fenced_remote_tasks VALUES(?,?,?,?)",
                   (task_id,idempotency_key,remote_id,fencing_token))
        _append_in_transaction(db, "FENCED_REMOTE_CREATE_ACCEPTED", task_id, {
            "task_id":task_id,"worker_id":worker_id,"fencing_token":fencing_token,
            "idempotency_key":idempotency_key,"remote_task_id":remote_id})
        db.commit()
        return {"status":"CREATED","remote_task_id":remote_id,"fencing_token":fencing_token}
    except Exception:
        db.rollback(); raise
    finally:
        db.close()

def inspect_lease_state(database, task_id):
    ledger = WoodLedger(database); db = _connect(database)
    try:
        lease = db.execute("SELECT * FROM lease_state WHERE task_id=?", (task_id,)).fetchone()
        remote = db.execute("SELECT * FROM fenced_remote_tasks WHERE task_id=?", (task_id,)).fetchone()
        return {"lease":dict(lease) if lease else None,
                "remote_task":dict(remote) if remote else None,
                "events":ledger.task_events(task_id),"chain":ledger.verify_chain()}
    finally:
        db.close()


def proxy_forward_transaction(database, task_id, worker_id, fencing_token, fencing_epoch, idempotency_key, now_ms, request_id, forward):
    """Authorize a single MCP side effect and hold SQLite's write lock through forwarding.

    Lease takeover uses the same SQLite write lock. Thus a request cannot be
    admitted under token N, have the lease handed to N+1, and only then be
    forwarded by this single-host proxy. Requests delayed before this function
    are revalidated against the current lease and rejected when stale.
    """
    _init(database)
    db = _connect(database)
    try:
        db.execute("BEGIN IMMEDIATE")
        lease = db.execute("SELECT * FROM lease_state WHERE task_id=?", (task_id,)).fetchone()
        valid = bool(lease and lease["owner"] == worker_id
                     and lease["fencing_token"] == fencing_token
                     and lease["expires_at_ms"] > now_ms)
        payload = {"task_id":task_id,"worker_id":worker_id,
                   "fencing_token":fencing_token,"fencing_epoch":fencing_epoch,
                   "idempotency_key":idempotency_key,"request_id":request_id,
                   "checked_at_ms":now_ms,"decision":"ALLOW" if valid else "REJECT"}
        if not valid:
            payload["reason"] = "STALE_OR_EXPIRED_FENCING_TOKEN"
            _append_in_transaction(db,"EIS_FENCE_PROXY_REJECTED",task_id,payload)
            db.commit()
            return {"status":"REJECTED","reason":payload["reason"]}
        _append_in_transaction(db,"EIS_FENCE_PROXY_AUTHORIZED",task_id,payload)
        try:
            response = forward()
            _append_in_transaction(db,"EIS_FENCE_PROXY_FORWARDED",task_id,{
                **payload,"upstream_status":response.get("status"),
                "response_sha256":response.get("response_sha256")})
            db.commit()
            return {"status":"FORWARDED","response":response}
        except Exception as exc:
            _append_in_transaction(db,"EIS_FENCE_PROXY_UPSTREAM_ERROR",task_id,{
                **payload,"error":str(exc)})
            db.commit()
            raise
    except Exception:
        if db.in_transaction: db.rollback()
        raise
    finally:
        db.close()
