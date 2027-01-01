#!/usr/bin/env python3
"""Privacy-conscious, local JSONL event logger for EIS workflow studies."""
import argparse
import json
import sys
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def append_event(path, event):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n")


def read_events(path):
    events = []
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON on line {line_no}: {exc}") from exc
        required = {"event_id", "event_type", "timestamp", "workflow", "task_id", "session_id"}
        missing = required - item.keys()
        if missing:
            raise ValueError(f"line {line_no} missing fields: {', '.join(sorted(missing))}")
        events.append(item)
    return events


def validate(events):
    starts = {}
    stops = set()
    event_ids = set()
    deliverable_states = defaultdict(set)
    allowed_types = {"task_start", "task_stop", "effort", "iteration", "rework", "cost", "deliverable"}
    for index, e in enumerate(events, 1):
        sid = e["session_id"]
        event_id = e["event_id"]
        if not isinstance(event_id, str) or not event_id:
            raise ValueError(f"line {index}: event_id must be a non-empty string")
        if event_id in event_ids:
            raise ValueError(f"duplicate event_id: {event_id}")
        event_ids.add(event_id)
        try:
            timestamp = datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00"))
        except (TypeError, ValueError, AttributeError) as exc:
            raise ValueError(f"invalid timestamp for event {event_id}") from exc
        if timestamp.tzinfo is None:
            raise ValueError(f"timestamp must include a timezone for event {event_id}")
        kind = e["event_type"]
        if kind not in allowed_types:
            raise ValueError(f"unknown event_type: {kind}")
        if kind == "task_start":
            if sid in starts:
                raise ValueError(f"duplicate task_start for session {sid}")
            starts[sid] = e
            continue
        if sid not in starts:
            raise ValueError(f"event before task_start for session {sid}")
        if sid in stops:
            raise ValueError(f"event after task_stop for session {sid}")
        start_time = datetime.fromisoformat(starts[sid]["timestamp"].replace("Z", "+00:00"))
        if timestamp < start_time:
            raise ValueError(f"event precedes task_start for session {sid}")
        if kind == "task_stop":
            stops.add(sid)
        elif kind == "effort":
            if "minutes" not in e or float(e["minutes"]) < 0:
                raise ValueError("effort minutes must be present and non-negative")
        elif kind == "rework":
            if "hours" not in e or float(e["hours"]) < 0:
                raise ValueError("rework hours must be present and non-negative")
        elif kind == "cost":
            if not e.get("category") or not e.get("currency") or "amount" not in e or float(e["amount"]) < 0:
                raise ValueError("cost requires category, currency, and non-negative amount")
        elif kind == "deliverable":
            artifact = e.get("artifact_ref")
            status = e.get("status")
            if not artifact or status not in {"submitted", "accepted", "independently_reproduced"}:
                raise ValueError("deliverable requires artifact_ref and a recognized status")
            states = deliverable_states[artifact]
            expected = {
                "submitted": set(),
                "accepted": {"submitted"},
                "independently_reproduced": {"submitted", "accepted"},
            }[status]
            if states != expected:
                raise ValueError(f"invalid deliverable transition for {artifact}: {status} after {sorted(states)}")
            states.add(status)
    return starts, stops


def summary(events):
    starts, stops = validate(events)
    groups = {}
    for sid, start in starts.items():
        key = (start["workflow"], start["task_id"])
        g = groups.setdefault(key, {
            "workflow": key[0], "task_id": key[1], "sessions": 0,
            "completed_sessions": 0, "elapsed_hours": 0.0,
            "human_hours": 0.0, "iterations": 0, "rework_hours": 0.0,
            "cost_by_category_currency": {}, "deliverables_submitted": 0,
            "deliverables_accepted": 0, "independently_reproduced": 0,
        })
        g["sessions"] += 1
    by_session = defaultdict(list)
    for e in events:
        by_session[e["session_id"]].append(e)

    for sid, start in starts.items():
        key = (start["workflow"], start["task_id"])
        g = groups[key]
        stop_event = next((e for e in by_session[sid] if e["event_type"] == "task_stop"), None)
        if stop_event:
            t0 = datetime.fromisoformat(start["timestamp"].replace("Z", "+00:00"))
            t1 = datetime.fromisoformat(stop_event["timestamp"].replace("Z", "+00:00"))
            seconds = (t1 - t0).total_seconds()
            if seconds < 0:
                raise ValueError(f"stop precedes start for session {sid}")
            g["elapsed_hours"] += seconds / 3600
            g["completed_sessions"] += 1
        for e in by_session[sid]:
            kind = e["event_type"]
            if kind == "effort":
                minutes = float(e["minutes"])
                if minutes < 0:
                    raise ValueError("effort minutes cannot be negative")
                g["human_hours"] += minutes / 60
            elif kind == "iteration":
                g["iterations"] += 1
            elif kind == "rework":
                hours = float(e["hours"])
                if hours < 0:
                    raise ValueError("rework hours cannot be negative")
                g["rework_hours"] += hours
            elif kind == "cost":
                amount = float(e["amount"])
                if amount < 0:
                    raise ValueError("cost amount cannot be negative")
                ck = f'{e["category"]}:{e["currency"]}'
                g["cost_by_category_currency"][ck] = g["cost_by_category_currency"].get(ck, 0.0) + amount
            elif kind == "deliverable":
                status = e["status"]
                if status == "submitted":
                    g["deliverables_submitted"] += 1
                elif status == "accepted":
                    g["deliverables_accepted"] += 1
                elif status == "independently_reproduced":
                    g["independently_reproduced"] += 1
                else:
                    raise ValueError(f"unknown deliverable status: {status}")

    output = []
    for g in groups.values():
        submitted = g["deliverables_submitted"]
        g["acceptance_rate"] = (g["deliverables_accepted"] / submitted) if submitted else None
        g["independent_reproduction_rate"] = (
            g["independently_reproduced"] / g["deliverables_accepted"]
            if g["deliverables_accepted"] else None
        )
        g["human_hours_per_independently_reproduced_deliverable"] = (
            g["human_hours"] / g["independently_reproduced"]
            if g["independently_reproduced"] else None
        )
        g["total_cost_by_currency"] = {}
        for ck, amount in g["cost_by_category_currency"].items():
            category, currency = ck.rsplit(":", 1)
            g["total_cost_by_currency"][currency] = g["total_cost_by_currency"].get(currency, 0.0) + amount
        g["cost_per_independently_reproduced_deliverable_by_currency"] = {
            currency: amount / g["independently_reproduced"]
            for currency, amount in g["total_cost_by_currency"].items()
        } if g["independently_reproduced"] else {}
        g["cost_by_category_currency"] = dict(sorted(g["cost_by_category_currency"].items()))
        output.append(g)
    return {"schema_version": "1.0", "generated_at": now(), "groups": sorted(output, key=lambda x: (x["workflow"], x["task_id"]))}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start")
    p.add_argument("--ledger", required=True); p.add_argument("--workflow", required=True)
    p.add_argument("--task-id", required=True); p.add_argument("--label", required=True)
    p.add_argument("--source-or-run-id", default="")
    p = sub.add_parser("stop")
    p.add_argument("--ledger", required=True); p.add_argument("--session-id", required=True)
    p = sub.add_parser("effort")
    p.add_argument("--ledger", required=True); p.add_argument("--session-id", required=True)
    p.add_argument("--minutes", required=True, type=float)
    p = sub.add_parser("event")
    p.add_argument("--ledger", required=True); p.add_argument("--session-id", required=True)
    p.add_argument("--kind", choices=["iteration", "rework"], required=True)
    p.add_argument("--hours", type=float, default=0.0)
    p = sub.add_parser("cost")
    p.add_argument("--ledger", required=True); p.add_argument("--session-id", required=True)
    p.add_argument("--category", required=True); p.add_argument("--amount", required=True, type=float)
    p.add_argument("--currency", default="USD")
    p = sub.add_parser("deliverable")
    p.add_argument("--ledger", required=True); p.add_argument("--session-id", required=True)
    p.add_argument("--status", choices=["submitted", "accepted", "independently_reproduced"], required=True)
    p.add_argument("--artifact-ref", required=True); p.add_argument("--reviewer", default="")
    p = sub.add_parser("summary")
    p.add_argument("--ledger", required=True); p.add_argument("--out")
    args = parser.parse_args(argv)

    try:
        if args.command == "start":
            sid = str(uuid.uuid4())
            append_event(args.ledger, {"event_id": str(uuid.uuid4()), "event_type": "task_start",
                "timestamp": now(), "workflow": args.workflow, "task_id": args.task_id,
                "session_id": sid, "label": args.label, "source_or_run_id": args.source_or_run_id})
            print(sid)
            return 0
        events = read_events(args.ledger)
        starts, _ = validate(events)
        if args.command == "summary":
            result = summary(events)
            payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
            if args.out:
                Path(args.out).write_text(payload, encoding="utf-8")
            else:
                print(payload, end="")
            return 0
        if args.session_id not in starts:
            raise ValueError(f"unknown session_id: {args.session_id}")
        start = starts[args.session_id]
        event = {"event_id": str(uuid.uuid4()), "timestamp": now(),
            "workflow": start["workflow"], "task_id": start["task_id"],
            "session_id": args.session_id}
        if args.command == "stop":
            event["event_type"] = "task_stop"
        elif args.command == "effort":
            if args.minutes < 0: raise ValueError("minutes cannot be negative")
            event.update(event_type="effort", minutes=args.minutes)
        elif args.command == "event":
            if args.kind == "rework" and args.hours < 0: raise ValueError("hours cannot be negative")
            event.update(event_type=args.kind)
            if args.kind == "rework": event["hours"] = args.hours
        elif args.command == "cost":
            if args.amount < 0: raise ValueError("amount cannot be negative")
            event.update(event_type="cost", category=args.category, amount=args.amount, currency=args.currency)
        elif args.command == "deliverable":
            event.update(event_type="deliverable", status=args.status,
                         artifact_ref=args.artifact_ref, reviewer=args.reviewer)
        append_event(args.ledger, event)
        return 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
