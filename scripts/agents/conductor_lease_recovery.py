"""Fenced lease/heartbeat/cancellation/recovery layer for single-host EIS Conductor."""
from __future__ import annotations
import hashlib, json, sqlite3, time
from typing import Any, Callable
from conductor_durable import ConductorError, DurableConductor

class LeaseRecoveryConductor(DurableConductor):
    def __init__(self, database: str, busy_timeout_ms: int = 10000,
                 clock: Callable[[], float] = time.time):
        self.clock = clock
        super().__init__(database, busy_timeout_ms)
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS lease_generations(
              task_id TEXT PRIMARY KEY REFERENCES tasks(task_id),
              generation INTEGER NOT NULL CHECK(generation>0));
            CREATE TABLE IF NOT EXISTS attempt_leases(
              task_id TEXT NOT NULL, attempt_id TEXT NOT NULL, worker_id TEXT NOT NULL,
              generation INTEGER NOT NULL CHECK(generation>0), leased_at REAL NOT NULL,
              heartbeat_at REAL NOT NULL, expires_at REAL NOT NULL,
              status TEXT NOT NULL CHECK(status IN
                ('ACTIVE','CANCEL_REQUESTED','CANCELLED','EXPIRED','RESULT_RECEIVED')),
              PRIMARY KEY(task_id,attempt_id), UNIQUE(task_id,generation),
              FOREIGN KEY(task_id,attempt_id) REFERENCES attempts(task_id,attempt_id));
            CREATE INDEX IF NOT EXISTS attempt_leases_live
              ON attempt_leases(task_id,status,expires_at);
            """)

    def _expire_due(self, db: sqlite3.Connection, task_id: str, now: float):
        rows=db.execute("""SELECT attempt_id,worker_id,generation FROM attempt_leases
          WHERE task_id=? AND status IN ('ACTIVE','CANCEL_REQUESTED') AND expires_at<=?""",
          (task_id,now)).fetchall()
        for r in rows:
            db.execute("UPDATE attempt_leases SET status='EXPIRED' WHERE task_id=? AND attempt_id=?",
                       (task_id,r['attempt_id']))
            self._event(db,task_id,'LEASE_EXPIRED',
                        {'worker_id':r['worker_id'],'generation':r['generation']},r['attempt_id'])
        return [dict(r) for r in rows]

    def acquire_lease(self, task_id: str, attempt_id: str, worker_id: str,
                      ttl_seconds: float=30.0) -> int:
        if not attempt_id or not worker_id or ttl_seconds<=0:
            raise ConductorError('attempt_id, worker_id and positive ttl_seconds required')
        now=self.clock()
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                task=db.execute('SELECT * FROM tasks WHERE task_id=?',(task_id,)).fetchone()
                if task is None: raise ConductorError('unknown task')
                if task['state'] in ('ACCEPTED','REJECTED'): raise ConductorError('task is resolved')
                self._expire_due(db,task_id,now)
                live=db.execute("""SELECT COUNT(*) n FROM attempt_leases WHERE task_id=?
                  AND status IN ('ACTIVE','CANCEL_REQUESTED') AND expires_at>?""",(task_id,now)).fetchone()['n']
                if live>=task['max_concurrency']: raise ConductorError('concurrency budget exhausted')
                prior=db.execute('SELECT generation FROM lease_generations WHERE task_id=?',(task_id,)).fetchone()
                gen=(prior['generation'] if prior else 0)+1
                db.execute("""INSERT INTO lease_generations VALUES(?,?)
                  ON CONFLICT(task_id) DO UPDATE SET generation=excluded.generation""",(task_id,gen))
                db.execute("""INSERT INTO attempts(task_id,attempt_id,worker_id,state,leased_at)
                  VALUES(?,?,?,'RUNNING',?)""",(task_id,attempt_id,worker_id,now))
                db.execute("INSERT INTO attempt_leases VALUES(?,?,?,?,?,?,?,'ACTIVE')",
                  (task_id,attempt_id,worker_id,gen,now,now,now+ttl_seconds))
                self._event(db,task_id,'ATTEMPT_LEASED',
                  {'worker_id':worker_id,'generation':gen,'expires_at':now+ttl_seconds},attempt_id)
                db.commit(); return gen
            except Exception:
                db.rollback(); raise

    def _lease(self, db, task_id, attempt_id, generation):
        row=db.execute('SELECT * FROM attempt_leases WHERE task_id=? AND attempt_id=?',
                       (task_id,attempt_id)).fetchone()
        if row is None or row['generation']!=generation:
            raise ConductorError('stale or unknown fencing generation')
        return row

    def heartbeat(self, task_id: str, attempt_id: str, generation: int,
                  ttl_seconds: float=30.0) -> float:
        if ttl_seconds<=0: raise ConductorError('positive ttl_seconds required')
        now=self.clock()
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                row=self._lease(db,task_id,attempt_id,generation)
                if row['status']!='ACTIVE' or row['expires_at']<=now:
                    # Persist expiry before returning the rejection.
                    if row['status']=='ACTIVE':
                        self._expire_due(db,task_id,now); db.commit()
                    else: db.rollback()
                    raise ConductorError('lease is not renewable')
                expiry=now+ttl_seconds
                db.execute("""UPDATE attempt_leases SET heartbeat_at=?,expires_at=?
                  WHERE task_id=? AND attempt_id=? AND generation=? AND status='ACTIVE'""",
                  (now,expiry,task_id,attempt_id,generation))
                self._event(db,task_id,'LEASE_HEARTBEAT',
                  {'generation':generation,'expires_at':expiry},attempt_id)
                db.commit(); return expiry
            except Exception:
                if db.in_transaction: db.rollback()
                raise

    def request_cancel(self, task_id: str, attempt_id: str) -> str:
        now=self.clock()
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                row=db.execute('SELECT * FROM attempt_leases WHERE task_id=? AND attempt_id=?',
                               (task_id,attempt_id)).fetchone()
                if row is None: raise ConductorError('unknown attempt lease')
                if row['status']=='RESULT_RECEIVED':
                    raise ConductorError('result already committed; cancellation lost the race')
                if row['status'] in ('CANCEL_REQUESTED','CANCELLED'): db.commit(); return 'DUPLICATE_NOOP'
                if row['status']!='ACTIVE' or row['expires_at']<=now:
                    if row['status']=='ACTIVE': self._expire_due(db,task_id,now); db.commit()
                    else: db.rollback()
                    raise ConductorError('attempt is not cancellable')
                db.execute("UPDATE attempt_leases SET status='CANCEL_REQUESTED' WHERE task_id=? AND attempt_id=?",
                           (task_id,attempt_id))
                self._event(db,task_id,'CANCEL_REQUESTED',{'generation':row['generation']},attempt_id)
                db.commit(); return 'CANCEL_REQUESTED'
            except Exception:
                if db.in_transaction: db.rollback()
                raise

    def acknowledge_cancel(self, task_id: str, attempt_id: str, generation: int) -> str:
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                row=self._lease(db,task_id,attempt_id,generation)
                if row['status']=='CANCELLED': db.commit(); return 'DUPLICATE_NOOP'
                if row['status']!='CANCEL_REQUESTED': raise ConductorError('cancellation was not requested')
                db.execute("UPDATE attempt_leases SET status='CANCELLED' WHERE task_id=? AND attempt_id=?",
                           (task_id,attempt_id))
                self._event(db,task_id,'CANCEL_ACKNOWLEDGED',{'generation':generation},attempt_id)
                db.commit(); return 'CANCELLED'
            except Exception:
                if db.in_transaction: db.rollback()
                raise

    def record_result_fenced(self, task_id: str, attempt_id: str, generation: int,
                             result: dict[str,Any]) -> str:
        payload=json.dumps(result,sort_keys=True,separators=(',',':'))
        digest=hashlib.sha256(payload.encode()).hexdigest(); now=self.clock()
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                lease=self._lease(db,task_id,attempt_id,generation)
                prior=db.execute('SELECT payload_sha256 FROM results WHERE task_id=? AND attempt_id=?',
                                 (task_id,attempt_id)).fetchone()
                if prior:
                    if prior['payload_sha256']==digest and lease['status']=='RESULT_RECEIVED':
                        db.commit(); return 'DUPLICATE_NOOP'
                    raise ConductorError('conflicting duplicate result')
                if lease['status']!='ACTIVE' or lease['expires_at']<=now:
                    if lease['status']=='ACTIVE': self._expire_due(db,task_id,now); db.commit()
                    else: db.rollback()
                    raise ConductorError('result rejected: lease is expired, cancelled, or closed')
                db.execute('INSERT INTO results VALUES(?,?,?,?,?)',
                           (task_id,attempt_id,payload,digest,now))
                db.execute("UPDATE attempts SET state='RESULT_RECEIVED' WHERE task_id=? AND attempt_id=?",
                           (task_id,attempt_id))
                db.execute("UPDATE attempt_leases SET status='RESULT_RECEIVED' WHERE task_id=? AND attempt_id=?",
                           (task_id,attempt_id))
                self._event(db,task_id,'RESULT_RECORDED',
                  {'payload_sha256':digest,'generation':generation,'worker_status':result.get('status')},attempt_id)
                db.commit(); return 'RESULT_RECORDED'
            except Exception:
                if db.in_transaction: db.rollback()
                raise

    def recover_expired(self, task_id: str|None=None):
        now=self.clock()
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                ids=([task_id] if task_id is not None else
                     [r['task_id'] for r in db.execute('SELECT task_id FROM tasks').fetchall()])
                recovered=[]
                for tid in ids: recovered.extend(self._expire_due(db,tid,now))
                db.commit(); return recovered
            except Exception:
                db.rollback(); raise

    def lease_snapshot(self, task_id: str):
        with self._connect() as db:
            rows=db.execute("""SELECT attempt_id,worker_id,generation,leased_at,heartbeat_at,
              expires_at,status FROM attempt_leases WHERE task_id=? ORDER BY generation""",
              (task_id,)).fetchall()
            return [dict(r) for r in rows]
