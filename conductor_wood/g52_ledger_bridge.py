#!/usr/bin/env python3
"""Narrow CLI bridge from the live MCP test client into the real WoodLedger."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "conductor_wood"))
from ledger import WoodLedger
from recovery import (
    begin_remote_create,
    record_remote_task_observed,
    mark_remote_create_ambiguous,
    reconcile_remote_task,
)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--task", required=True)
    parser.add_argument("--attempt", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("command", choices=["begin", "observe", "ambiguous", "reconcile", "inspect"])
    parser.add_argument("--remote-id")
    parser.add_argument("--reason", default="MCP_TRANSPORT_RESPONSE_LOST")
    args = parser.parse_args()

    ledger = WoodLedger(args.db)
    try:
        if args.command == "begin":
            result = begin_remote_create(ledger, args.task, args.attempt, args.key)
        elif args.command == "observe":
            if not args.remote_id:
                raise ValueError("--remote-id required")
            result = record_remote_task_observed(
                ledger, args.task, args.attempt, args.remote_id
            )
        elif args.command == "ambiguous":
            mark_remote_create_ambiguous(
                ledger, args.task, args.attempt, args.reason
            )
            result = {"status": "AMBIGUOUS_RECORDED",
                      "automatic_retry_permitted": False}
        elif args.command == "reconcile":
            result = reconcile_remote_task(ledger, args.task, args.attempt, None)
        else:
            result = {
                "events": [
                    {"event_id": e["event_id"], "event_type": e["event_type"],
                     "payload": e["payload"], "event_sha256": e["event_sha256"]}
                    for e in ledger.task_events(args.task)
                ],
                "chain": ledger.verify_chain(),
            }
        print(json.dumps(result, sort_keys=True))
        return 0
    finally:
        # Connections are short-lived per ledger operation; closing the wrapper
        # makes the restart boundary explicit and portable.
        del ledger

if __name__ == "__main__":
    raise SystemExit(main())
