"""G5.1 fail-closed remote-task creation and recovery primitives.

This module records Conductor-side intent and durable remote-task observations.
It does not claim MCP itself supplies idempotency or durable server state.
"""
from __future__ import annotations

from typing import Any
from ledger import WoodLedger


def _events(ledger: WoodLedger, task_id: str) -> list[dict[str, Any]]:
    return ledger.task_events(task_id)


def begin_remote_create(
    ledger: WoodLedger, task_id: str, attempt_id: str, idempotency_key: str
) -> dict[str, Any]:
    if not all(isinstance(x, str) and x for x in (task_id, attempt_id, idempotency_key)):
        raise ValueError("task, attempt and idempotency key are required")
    events = _events(ledger, task_id)
    intents = [e for e in events if e["event_type"] == "REMOTE_TASK_CREATE_INTENT"]
    if intents:
        prior = intents[0]["payload"]
        if prior != {"task_id": task_id, "attempt_id": attempt_id,
                     "idempotency_key": idempotency_key}:
            raise ValueError("conflicting remote task creation intent")
        return {"status": "INTENT_ALREADY_RECORDED", **prior}
    payload = {"task_id": task_id, "attempt_id": attempt_id,
               "idempotency_key": idempotency_key}
    ledger.append("REMOTE_TASK_CREATE_INTENT", task_id, payload)
    return {"status": "INTENT_RECORDED", **payload}


def record_remote_task_observed(
    ledger: WoodLedger, task_id: str, attempt_id: str, service_task_id: str
) -> dict[str, Any]:
    if not service_task_id:
        raise ValueError("remote service task ID is required")
    events = _events(ledger, task_id)
    intents = [e for e in events if e["event_type"] == "REMOTE_TASK_CREATE_INTENT"]
    if not intents or intents[0]["payload"].get("attempt_id") != attempt_id:
        raise ValueError("remote task observation has no matching durable intent")
    observed = [e for e in events if e["event_type"] == "REMOTE_TASK_ID_OBSERVED"]
    if observed:
        prior = observed[0]["payload"].get("service_task_id")
        if prior != service_task_id:
            raise ValueError("conflicting remote task IDs for one attempt")
        return {"status": "ALREADY_OBSERVED", "service_task_id": prior}
    ledger.append("REMOTE_TASK_ID_OBSERVED", task_id, {
        "task_id": task_id, "attempt_id": attempt_id,
        "service_task_id": service_task_id,
    })
    return {"status": "OBSERVED", "service_task_id": service_task_id}


def mark_remote_create_ambiguous(
    ledger: WoodLedger, task_id: str, attempt_id: str, reason: str
) -> None:
    if not any(e["event_type"] == "REMOTE_TASK_CREATE_INTENT"
               and e["payload"].get("attempt_id") == attempt_id
               for e in _events(ledger, task_id)):
        raise ValueError("cannot mark ambiguity without a durable create intent")
    if any(e["event_type"] == "REMOTE_TASK_CREATE_AMBIGUOUS"
           and e["payload"].get("attempt_id") == attempt_id
           for e in _events(ledger, task_id)):
        return
    ledger.append("REMOTE_TASK_CREATE_AMBIGUOUS", task_id, {
        "task_id": task_id, "attempt_id": attempt_id, "reason": reason,
        "automatic_retry_permitted": False,
    })


def reconcile_remote_task(
    ledger: WoodLedger, task_id: str, attempt_id: str,
    durable_journal_entry: dict[str, Any] | None,
) -> dict[str, Any]:
    """Reconcile only from a durable ID; never initiates or retries remote create."""
    events = _events(ledger, task_id)
    intents = [e for e in events if e["event_type"] == "REMOTE_TASK_CREATE_INTENT"
               and e["payload"].get("attempt_id") == attempt_id]
    if not intents:
        return {"status": "REJECTED", "reason": "CREATE_INTENT_NOT_FOUND"}
    expected_key = intents[0]["payload"].get("idempotency_key")
    observed = [e for e in events if e["event_type"] == "REMOTE_TASK_ID_OBSERVED"
                and e["payload"].get("attempt_id") == attempt_id]
    if observed:
        remote_id = observed[0]["payload"]["service_task_id"]
        if any(e["payload"]["service_task_id"] != remote_id for e in observed):
            return {"status": "REJECTED", "reason": "CONFLICTING_REMOTE_TASK_IDS"}
        if (durable_journal_entry is not None
                and (durable_journal_entry.get("task_id") != task_id
                     or durable_journal_entry.get("attempt_id") != attempt_id
                     or durable_journal_entry.get("idempotency_key") != expected_key
                     or durable_journal_entry.get("service_task_id") != remote_id)):
            return {"status": "REJECTED", "reason": "JOURNAL_LEDGER_IDENTITY_CONFLICT"}
        return {"status": "RECONCILED", "service_task_id": remote_id,
                "source": "CONDUCTOR_LEDGER"}
    ambiguous = any(e["event_type"] == "REMOTE_TASK_CREATE_AMBIGUOUS"
                    and e["payload"].get("attempt_id") == attempt_id for e in events)
    if durable_journal_entry is not None:
        if (durable_journal_entry.get("task_id") != task_id
                or durable_journal_entry.get("attempt_id") != attempt_id
                or durable_journal_entry.get("idempotency_key") != expected_key
                or not durable_journal_entry.get("service_task_id")):
            return {"status": "REJECTED", "reason": "JOURNAL_IDENTITY_MISMATCH"}
        recorded = record_remote_task_observed(
            ledger, task_id, attempt_id, durable_journal_entry["service_task_id"]
        )
        return {"status": "RECONCILED", "service_task_id": recorded["service_task_id"],
                "source": "DURABLE_CLIENT_JOURNAL"}
    if ambiguous:
        return {"status": "INCONCLUSIVE",
                "reason": "REMOTE_CREATE_OUTCOME_UNKNOWN_REQUIRES_PROVIDER_RECONCILIATION",
                "automatic_retry_permitted": False}
    return {"status": "CREATE_NOT_YET_ATTEMPTED",
            "automatic_retry_permitted": False}
