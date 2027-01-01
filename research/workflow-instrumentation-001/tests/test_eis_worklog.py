import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "eis_worklog.py"
spec = importlib.util.spec_from_file_location("eis_worklog", SCRIPT)
worklog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worklog)


class WorklogTests(unittest.TestCase):
    def test_aggregate_keeps_workflows_separate_and_computes_verified_cost(self):
        events = [
            {"event_id":"1","event_type":"task_start","timestamp":"2027-01-01T10:00:00Z","workflow":"EIS_LLM_ASSISTED","task_id":"T1","session_id":"S1"},
            {"event_id":"2","event_type":"effort","timestamp":"2027-01-01T10:15:00Z","workflow":"EIS_LLM_ASSISTED","task_id":"T1","session_id":"S1","minutes":30},
            {"event_id":"3","event_type":"cost","timestamp":"2027-01-01T10:15:00Z","workflow":"EIS_LLM_ASSISTED","task_id":"T1","session_id":"S1","category":"llm_tool","amount":2.0,"currency":"USD"},
            {"event_id":"4","event_type":"deliverable","timestamp":"2027-01-01T10:15:00Z","workflow":"EIS_LLM_ASSISTED","task_id":"T1","session_id":"S1","status":"submitted","artifact_ref":"commit-a"},
            {"event_id":"5","event_type":"deliverable","timestamp":"2027-01-01T10:15:00Z","workflow":"EIS_LLM_ASSISTED","task_id":"T1","session_id":"S1","status":"accepted","artifact_ref":"commit-a"},
            {"event_id":"6","event_type":"deliverable","timestamp":"2027-01-01T10:15:00Z","workflow":"EIS_LLM_ASSISTED","task_id":"T1","session_id":"S1","status":"independently_reproduced","artifact_ref":"commit-a","reviewer":"reviewer-b","evidence_ref":"run-b"},
            {"event_id":"7","event_type":"task_stop","timestamp":"2027-01-01T11:00:00Z","workflow":"EIS_LLM_ASSISTED","task_id":"T1","session_id":"S1"},
            {"event_id":"8","event_type":"task_start","timestamp":"2027-01-01T10:00:00Z","workflow":"CONVENTIONAL_COMPARATOR","task_id":"T1","session_id":"S2"},
            {"event_id":"9","event_type":"task_stop","timestamp":"2027-01-01T10:30:00Z","workflow":"CONVENTIONAL_COMPARATOR","task_id":"T1","session_id":"S2"},
        ]
        result = worklog.summary(events)
        self.assertEqual(len(result["groups"]), 2)
        assisted = next(g for g in result["groups"] if g["workflow"] == "EIS_LLM_ASSISTED")
        self.assertAlmostEqual(assisted["elapsed_hours"], 1.0)
        self.assertAlmostEqual(assisted["human_hours"], 0.5)
        self.assertEqual(assisted["independently_reproduced"], 1)
        self.assertEqual(assisted["cost_per_independently_reproduced_deliverable_by_currency"]["USD"], 2.0)

    def test_rejects_stop_without_start(self):
        event = {"event_id":"1","event_type":"task_stop","timestamp":"2027-01-01T10:00:00Z","workflow":"X","task_id":"T","session_id":"S"}
        with self.assertRaises(ValueError):
            worklog.validate([event])

    def test_empty_denominator_is_not_zero_cost(self):
        event = {"event_id":"1","event_type":"task_start","timestamp":"2027-01-01T10:00:00Z","workflow":"X","task_id":"T","session_id":"S"}
        group = worklog.summary([event])["groups"][0]
        self.assertEqual(group["cost_per_independently_reproduced_deliverable_by_currency"], {})
        self.assertIsNone(group["human_hours_per_independently_reproduced_deliverable"])


    def test_rejects_duplicate_event_ids(self):
        event = {"event_id":"same","event_type":"task_start","timestamp":"2027-01-01T10:00:00Z","workflow":"X","task_id":"T","session_id":"S"}
        with self.assertRaisesRegex(ValueError, "duplicate event_id"):
            worklog.validate([event, dict(event)])

    def test_rejects_timezone_free_timestamp(self):
        event = {"event_id":"1","event_type":"task_start","timestamp":"2027-01-01T10:00:00","workflow":"X","task_id":"T","session_id":"S"}
        with self.assertRaisesRegex(ValueError, "timezone"):
            worklog.validate([event])

    def test_rejects_acceptance_without_submission(self):
        event = {"event_id":"1","event_type":"task_start","timestamp":"2027-01-01T10:00:00Z","workflow":"X","task_id":"T","session_id":"S"}
        accepted = {"event_id":"2","event_type":"deliverable","timestamp":"2027-01-01T10:01:00Z","workflow":"X","task_id":"T","session_id":"S","status":"accepted","artifact_ref":"commit-a"}
        with self.assertRaisesRegex(ValueError, "invalid deliverable transition"):
            worklog.validate([event, accepted])

    def test_rejects_event_after_stop(self):
        start = {"event_id":"1","event_type":"task_start","timestamp":"2027-01-01T10:00:00Z","workflow":"X","task_id":"T","session_id":"S"}
        stop = {"event_id":"2","event_type":"task_stop","timestamp":"2027-01-01T10:10:00Z","workflow":"X","task_id":"T","session_id":"S"}
        effort = {"event_id":"3","event_type":"effort","timestamp":"2027-01-01T10:11:00Z","workflow":"X","task_id":"T","session_id":"S","minutes":5}
        with self.assertRaisesRegex(ValueError, "after task_stop"):
            worklog.validate([start, stop, effort])

    def test_jsonl_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "events.jsonl"
            event = {"event_id":"e","event_type":"task_start","timestamp":"2027-01-01T10:00:00Z","workflow":"X","task_id":"T","session_id":"S"}
            worklog.append_event(path, event)
            self.assertEqual(worklog.read_events(path), [event])


if __name__ == "__main__":
    unittest.main()
