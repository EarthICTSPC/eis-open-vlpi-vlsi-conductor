"""Executable reference semantics for EIS Conductor acceptance tests.

This is an in-memory test model, NOT a production/durable Conductor.
It defines the expected concurrency and idempotency behavior before storage
and transport adapters are selected.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass
from typing import Any


class ProtocolError(RuntimeError):
    pass


@dataclass(frozen=True)
class Task:
    task_id: str
    max_concurrency: int


class ReferenceConductor:
    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}
        self._active: dict[str, set[str]] = {}
        self._results: dict[tuple[str, str], str] = {}
        self._accepted: set[str] = set()
        self._side_effects: set[str] = set()
        self._lock = asyncio.Lock()

    async def register(self, task: Task) -> None:
        async with self._lock:
            if task.task_id in self._tasks:
                raise ProtocolError("task_id already registered")
            if task.max_concurrency < 1:
                raise ProtocolError("max_concurrency must be >= 1")
            self._tasks[task.task_id] = task
            self._active[task.task_id] = set()

    async def acquire_attempt(self, task_id: str, attempt_id: str) -> None:
        async with self._lock:
            task = self._tasks[task_id]
            active = self._active[task_id]
            if attempt_id in active:
                raise ProtocolError("attempt_id already active")
            if task_id in self._accepted:
                raise ProtocolError("task already accepted")
            if len(active) >= task.max_concurrency:
                raise ProtocolError("task concurrency budget exhausted")
            active.add(attempt_id)

    async def submit_result(
        self, task_id: str, attempt_id: str, result: dict[str, Any]
    ) -> str:
        """Accept one immutable result per attempt; duplicate identical delivery is a no-op."""
        canonical = json.dumps(result, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        key = (task_id, attempt_id)
        async with self._lock:
            if task_id not in self._tasks:
                raise ProtocolError("unknown task")
            prior = self._results.get(key)
            if prior is not None:
                if prior == digest:
                    return "DUPLICATE_NOOP"
                raise ProtocolError("conflicting result for existing attempt_id")
            if attempt_id not in self._active[task_id]:
                raise ProtocolError("result from unleased attempt")
            if task_id in self._accepted:
                raise ProtocolError("task already accepted")
            self._results[key] = digest
            self._active[task_id].remove(attempt_id)
            if result.get("status") == "SUCCEEDED" and result.get("acceptance_pass") is True:
                self._accepted.add(task_id)
                return "ACCEPTED"
            if result.get("status") == "SUCCEEDED":
                return "ACCEPTANCE_PENDING"
            return "RESULT_RECORDED"

    async def perform_side_effect_once(self, idempotency_key: str) -> bool:
        """Return True only for the first execution of a side-effect key."""
        async with self._lock:
            if idempotency_key in self._side_effects:
                return False
            self._side_effects.add(idempotency_key)
            return True

    async def snapshot(self, task_id: str) -> dict[str, Any]:
        async with self._lock:
            return {
                "active_attempts": sorted(self._active[task_id]),
                "result_attempts": sorted(
                    attempt for (task, attempt) in self._results if task == task_id
                ),
                "accepted": task_id in self._accepted,
                "side_effect_keys": sorted(self._side_effects),
            }
