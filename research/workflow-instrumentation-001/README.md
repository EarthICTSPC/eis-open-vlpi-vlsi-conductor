# EIS Workflow Instrumentation 001

**Status:** IMPLEMENTATION PROPOSAL / LOCAL EVENT LEDGER / NO PRODUCTIVITY CLAIMS

## Purpose

Instrument the design workflow so EIS can test whether an LLM-assisted, open-tool workflow reduces the cost and time required to produce independently verified engineering deliverables.

This is measurement infrastructure, not evidence that LLM assistance is faster or cheaper. Alpha 0.042's synthetic physical data is not changed.

## What is recorded

The local, append-only JSONL ledger records:
- task/session start and stop timestamps (wall-clock elapsed time);
- manually declared active human effort in minutes;
- iteration and rework events;
- tool/compute cost events with currency and category;
- deliverable submitted, accepted, and independently reproduced events.

Each event includes a workflow label (for example, `EIS_LLM_ASSISTED` or `CONVENTIONAL_COMPARATOR`), task ID, session ID, timestamp, and source/run identifier where available.

## Privacy and measurement boundaries

- The tool does not capture prompts, completions, source code, filenames, chat transcripts, credentials, or personal data.
- The user explicitly records effort and costs; no hidden monitoring or automatic account telemetry.
- Wall-clock elapsed time is not human effort. Human active effort is a separate manual `effort` event.
- A submitted deliverable is not accepted; an accepted deliverable is not independently reproduced.
- A reproduction event should name the independent reviewer/run and artifact reference.
- Tool cost must not be double-counted between LLM, EDA, compute, and other categories.
- Use the same task definition, scope, acceptance criteria, and evidence standard for assisted and comparator workflows.
- Do not attribute differences solely to LLMs unless the comparison controls for task difficulty, participant experience, tool access, and scope.

## Quick start

From the repository root:

```bash
python3 research/workflow-instrumentation-001/eis_worklog.py start \
  --ledger worklog.jsonl --workflow EIS_LLM_ASSISTED \
  --task-id PIC-MZI-001 --label "MZI component identity gate"

python3 research/workflow-instrumentation-001/eis_worklog.py effort \
  --ledger worklog.jsonl --session-id SESSION_ID --minutes 45

python3 research/workflow-instrumentation-001/eis_worklog.py event \
  --ledger worklog.jsonl --session-id SESSION_ID --kind iteration

python3 research/workflow-instrumentation-001/eis_worklog.py cost \
  --ledger worklog.jsonl --session-id SESSION_ID \
  --category llm_tool --amount 1.25 --currency USD

python3 research/workflow-instrumentation-001/eis_worklog.py deliverable \
  --ledger worklog.jsonl --session-id SESSION_ID \
  --status independently_reproduced --artifact-ref "commit-or-run-url" \
  --reviewer "reviewer-or-run-id"

python3 research/workflow-instrumentation-001/eis_worklog.py stop \
  --ledger worklog.jsonl --session-id SESSION_ID

python3 research/workflow-instrumentation-001/eis_worklog.py summary \
  --ledger worklog.jsonl --out worklog-summary.json
```

The `start` command prints the generated session ID. The ledger path should be private/local unless its contents have been reviewed for sharing. Do not commit raw work logs by default.

## Output metrics

Summary is grouped by workflow and task ID:
- sessions and completed sessions;
- elapsed wall-clock hours;
- manually recorded human hours;
- iterations and rework hours;
- cost by category and currency;
- submitted, accepted, and independently reproduced deliverables;
- acceptance and independent-reproduction rates;
- cost per independently reproduced deliverable, only when denominator is nonzero.

The report does not calculate a combined score or claim causal attribution. Currency totals remain separate.

## Gate sequence

- **G0 — schema and privacy review:** event fields and non-collection boundary accepted.
- **G1 — local CLI tests:** validation, append-only behavior, summary arithmetic.
- **G2 — workflow pilot:** instrument one bounded EIS task, recording assisted work.
- **G3 — matched comparator:** repeat a comparable task under a documented conventional workflow.
- **G4 — independent reproduction:** reviewer reproduces the deliverable and records a separate event.
- **G5 — analysis:** compare distributions and uncertainty; report confounders and missing data.
- **G6 — human acceptance:** EIS approves any interpretation before it is used in a Pareto decision.

Initial implementation can reach G1 only. No pilot data or measured productivity result is claimed.

## Reproduction

```bash
python3 -m unittest discover -s research/workflow-instrumentation-001/tests -v
```
