"""Experimental in-memory runtime scheduler adapter.

Behavioral reference: the EIS CONDUCTOR recovery, tenant-fairness, and weighted
scheduler TLA+ modules. This is an executable implementation, not a translation
or proof of those models. State is process-local and lost on restart.
"""
from __future__ import annotations
from collections import deque
from dataclasses import dataclass
from functools import wraps
from threading import RLock
from typing import Any


def _synchronized(method):
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return wrapper

@dataclass
class Job:
    job_id: str
    tenant: str
    cpu_units: int
    paid: bool
    authorization: dict[str, Any]
    status: str = "QUEUED"
    attempts: int = 0
    committed: bool = False
    completion_deliveries: int = 0
    result_digest: str | None = None

class RuntimeScheduler:
    """Bounded weighted-round-robin scheduler with retries and CPU accounting."""
    def __init__(self, *, max_active=2, max_queued=4, max_queued_per_tenant=2,
                 max_attempts=2, cpu_capacity=2, tenant_weights=None):
        weights = tenant_weights or {"A": 2, "B": 1}
        limits = (max_active, max_queued, max_queued_per_tenant, max_attempts, cpu_capacity)
        if any(not isinstance(v, int) or v <= 0 for v in limits):
            raise ValueError("scheduler limits must be positive integers")
        if not weights or any(not isinstance(v, int) or v <= 0 for v in weights.values()):
            raise ValueError("tenant_weights must contain positive integer weights")
        self._lock = RLock()
        self.max_active, self.max_queued = max_active, max_queued
        self.max_queued_per_tenant, self.max_attempts = max_queued_per_tenant, max_attempts
        self.cpu_capacity = cpu_capacity
        self.tenants = tuple(weights)
        self.weights, self.credits = dict(weights), dict(weights)
        self.turn = 0
        self.jobs: dict[str, Job] = {}
        self.queues = {t: deque() for t in self.tenants}
        self.active: set[str] = set()
        self.reserved_cpu = 0

    def _queued_count(self):
        return sum(len(q) for q in self.queues.values())

    @_synchronized
    def submit(self, job_id, tenant, *, cpu_units=1, paid=False, authorization=None):
        if not isinstance(job_id, str) or not job_id:
            raise ValueError("job_id must be a non-empty string")
        if job_id in self.jobs:
            raise ValueError("job_id already exists")
        if tenant not in self.queues:
            raise ValueError(f"unknown tenant: {tenant}")
        if not isinstance(cpu_units, int) or cpu_units <= 0 or cpu_units > self.cpu_capacity:
            raise ValueError("cpu_units must be positive and no greater than cpu_capacity")
        if self._queued_count() >= self.max_queued:
            raise RuntimeError("global queue capacity exhausted")
        if len(self.queues[tenant]) >= self.max_queued_per_tenant:
            raise RuntimeError(f"queue capacity exhausted for tenant {tenant}")
        authorization = dict(authorization or {})
        if paid and not self._paid_authorization_valid(authorization):
            raise PermissionError("paid workload requires matching approval, budget, operation, and input digest before admission")
        self.jobs[job_id] = Job(job_id, tenant, cpu_units, bool(paid), authorization)
        self.queues[tenant].append(job_id)
        return self.inspect(job_id)

    @staticmethod
    def _paid_authorization_valid(authorization):
        a = authorization
        return bool(a.get("approved") is True and a.get("budget_authorized") is True
                    and a.get("operation") and a.get("operation") == a.get("approved_operation")
                    and a.get("input_digest") and a.get("input_digest") == a.get("approved_digest"))

    @classmethod
    def _paid_gate(cls, job):
        return not job.paid or cls._paid_authorization_valid(job.authorization)

    def _tenant(self):
        return self.tenants[self.turn]

    def _advance(self):
        self.turn = (self.turn + 1) % len(self.tenants)

    def _refill(self):
        self.credits = dict(self.weights)
        self.turn = 0

    def _dispatch_from_tenant(self, tenant):
        q = self.queues[tenant]
        if not q or self.credits[tenant] <= 0:
            return None
        job = self.jobs[q[0]]
        if job.cpu_units + self.reserved_cpu > self.cpu_capacity or not self._paid_gate(job):
            return None
        q.popleft()
        job.status = "SCHEDULER_RESERVED"
        self.active.add(job.job_id)
        self.reserved_cpu += job.cpu_units
        self.credits[tenant] -= 1
        self._advance()
        return self.inspect(job.job_id)

    @_synchronized
    def dispatch_next(self):
        if len(self.active) >= self.max_active or self.reserved_cpu >= self.cpu_capacity:
            return None
        # Walk the current ticket cycle, skipping empty or currently blocked tenants.
        for _ in range(max(1, len(self.tenants) * (sum(self.credits.values()) + 1))):
            tenant = self._tenant()
            result = self._dispatch_from_tenant(tenant)
            if result is not None:
                return result
            self._advance()
        if self._queued_count() and len(self.active) < self.max_active and self.reserved_cpu < self.cpu_capacity:
            self._refill()
            for _ in range(len(self.tenants)):
                tenant = self._tenant()
                result = self._dispatch_from_tenant(tenant)
                if result is not None:
                    return result
                self._advance()
        return None

    @_synchronized
    def complete(self, job_id, result_digest):
        job = self._get(job_id)
        if not isinstance(result_digest, str) or not result_digest:
            raise ValueError("result_digest must be a non-empty string")
        if job.committed:
            if job.result_digest != result_digest:
                raise ValueError("duplicate completion has a conflicting result_digest")
            job.completion_deliveries += 1
            return self.inspect(job_id)
        if job_id not in self.active or job.status != "SCHEDULER_RESERVED":
            raise ValueError(f"job cannot complete from status {job.status}")
        job.completion_deliveries += 1
        job.status, job.committed, job.result_digest = "SUCCEEDED", True, result_digest
        self.active.remove(job_id)
        self.reserved_cpu -= job.cpu_units
        return self.inspect(job_id)

    @_synchronized
    def worker_lost(self, job_id):
        job = self._get(job_id)
        if job_id not in self.active or job.status != "SCHEDULER_RESERVED":
            raise ValueError(f"worker loss requires SCHEDULER_RESERVED job, got {job.status}")
        self.active.remove(job_id)
        self.reserved_cpu -= job.cpu_units
        job.attempts += 1
        job.status = "RETRY_WAIT" if job.attempts < self.max_attempts else "FAILED"
        return self.inspect(job_id)

    @_synchronized
    def requeue_retry(self, job_id):
        job = self._get(job_id)
        if job.status != "RETRY_WAIT":
            raise ValueError(f"retry requeue requires RETRY_WAIT, got {job.status}")
        if self._queued_count() >= self.max_queued:
            raise RuntimeError("global queue capacity exhausted")
        if len(self.queues[job.tenant]) >= self.max_queued_per_tenant:
            raise RuntimeError(f"queue capacity exhausted for tenant {job.tenant}")
        job.status = "QUEUED"
        self.queues[job.tenant].append(job_id)
        return self.inspect(job_id)

    @_synchronized
    def cancel(self, job_id):
        job = self._get(job_id)
        if job.status == "QUEUED":
            self.queues[job.tenant].remove(job_id)
        elif job.status == "SCHEDULER_RESERVED":
            self.active.remove(job_id)
            self.reserved_cpu -= job.cpu_units
        elif job.status == "CANCELLED":
            return self.inspect(job_id)
        else:
            raise ValueError(f"job cannot be cancelled from status {job.status}")
        job.status = "CANCELLED"
        return self.inspect(job_id)

    def _get(self, job_id):
        try:
            return self.jobs[job_id]
        except KeyError as exc:
            raise ValueError(f"unknown job_id: {job_id}") from exc

    @_synchronized
    def inspect(self, job_id):
        j = self._get(job_id)
        return {"job_id": j.job_id, "tenant": j.tenant, "status": j.status,
                "cpu_units": j.cpu_units, "paid": j.paid, "attempts": j.attempts,
                "committed": j.committed, "completion_deliveries": j.completion_deliveries,
                "result_digest": j.result_digest, "execution_performed": False,
                "scheduler_assigned": j.status in {"SCHEDULER_RESERVED", "SUCCEEDED"}}

    @_synchronized
    def snapshot(self):
        return {"queued": {t: list(q) for t, q in self.queues.items()},
                "active": sorted(self.active), "reserved_cpu": self.reserved_cpu,
                "credits": dict(self.credits), "turn": self._tenant(),
                "execution_enabled": False, "durability": False}
