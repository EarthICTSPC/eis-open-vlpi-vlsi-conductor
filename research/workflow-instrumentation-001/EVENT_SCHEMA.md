# Workflow event schema 1.0

One JSON object per line. Every event requires:
- `event_id`: unique UUID;
- `event_type`;
- `timestamp`: UTC ISO-8601;
- `workflow`: named experimental arm;
- `task_id`: matched task definition identifier;
- `session_id`: session UUID.

Event-specific fields:

| event_type | Required fields | Meaning |
|---|---|---|
| task_start | label, optional source_or_run_id | Begin a workflow session |
| task_stop | — | End session; elapsed time is wall-clock |
| effort | minutes | Manually reported active human effort |
| iteration | — | One substantive design/build iteration |
| rework | hours | Human time spent correcting/reworking |
| cost | category, amount, currency | Incremental cost; category/currency kept separate |
| deliverable | status, artifact_ref; reviewer for independent reproduction | Submitted, accepted, or independently reproduced artifact |

Allowed deliverable statuses: `submitted`, `accepted`, `independently_reproduced`.

## Required study protocol

A matched comparison must define before work begins:
1. identical task scope and acceptance criteria;
2. what counts as an iteration and rework;
3. active-effort accounting rules;
4. included/excluded tool and compute costs;
5. deliverable and independent reproduction criteria;
6. participant experience and available tools;
7. start/stop convention and treatment of interruptions.

Keep assisted and conventional workflow records separate. Do not pool currencies or infer missing costs as zero. Do not count an independent reproduction as an acceptance unless the acceptance event is also recorded.

The event ledger intentionally excludes prompt text, model responses, code contents, credentials, and personal data.
