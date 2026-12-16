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
        self._result_status: dict[tuple[str, str], str] = {}
        self._evaluator_decisions: dict[str, tuple[str, bool]] = {}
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
            self._result_status[key] = str(result.get("status", "UNKNOWN"))
            self._active[task_id].remove(attempt_id)
            # Worker-reported status never grants acceptance.
            return "RESULT_RECORDED"

    async def evaluate_acceptance(
        self, task_id: str, attempt_id: str, evaluator_id: str, passed: bool
    ) -> str:
        """Only a separately named evaluator can resolve a recorded result."""
        if not evaluator_id.strip():
            raise ProtocolError("evaluator_id is required")
        async with self._lock:
            key = (task_id, attempt_id)
            if key not in self._results:
                raise ProtocolError("cannot evaluate an unrecorded result")
            prior = self._evaluator_decisions.get(task_id)
            decision = (evaluator_id, passed)
            if prior is not None:
                if prior == decision:
                    return "DUPLICATE_NOOP"
                raise ProtocolError("conflicting acceptance decision")
            self._evaluator_decisions[task_id] = decision
            if passed:
                self._accepted.add(task_id)
                return "ACCEPT"
            return "REJECT"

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
                "evaluator_decision": self._evaluator_decisions.get(task_id),
                "side_effect_keys": sorted(self._side_effects),
            }
