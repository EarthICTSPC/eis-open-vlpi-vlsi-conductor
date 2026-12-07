import unittest

from harness.conductor_interface import ConductorInterface

DIGEST = "sha256:" + "a" * 64


class ConductorInterfaceTests(unittest.TestCase):
    def setUp(self):
        self.service = ConductorInterface(capacity=2)

    def test_capabilities_disclose_non_execution(self):
        caps = self.service.get_capabilities()
        self.assertFalse(caps["execution_enabled"])
        self.assertFalse(caps["durability"])
        self.assertFalse(caps["remote_dispatch_enabled"])

    def test_submit_inspect_cancel_and_evidence(self):
        job = self.service.submit_workload(DIGEST, "validation", "key-1")
        self.assertEqual(job["status"], "QUEUED")
        self.assertFalse(job["execution_performed"])
        self.assertEqual(self.service.inspect_job(job["job_id"])["manifest_digest"], DIGEST)
        receipt = self.service.retrieve_evidence(job["job_id"])
        self.assertEqual(receipt["evidence_kind"], "submission_receipt")
        self.assertFalse(receipt["physical_qualification"])
        cancelled = self.service.cancel_job(job["job_id"], "operator requested cancellation")
        self.assertEqual(cancelled["status"], "CANCELLED")

    def test_idempotent_replay_returns_same_job(self):
        first = self.service.submit_workload(DIGEST, "validation", "same-key")
        replay = self.service.submit_workload(DIGEST, "validation", "same-key")
        self.assertEqual(first["job_id"], replay["job_id"])
        self.assertTrue(replay["idempotent_replay"])

    def test_idempotency_key_cannot_change_request(self):
        self.service.submit_workload(DIGEST, "validation", "same-key")
        with self.assertRaisesRegex(ValueError, "different request"):
            self.service.submit_workload(DIGEST, "simulation", "same-key")

    def test_capacity_is_bounded_and_cancel_releases_slot(self):
        first = self.service.submit_workload(DIGEST, "validation", "key-1")
        self.service.submit_workload(DIGEST, "layout_export", "key-2")
        with self.assertRaisesRegex(RuntimeError, "capacity exhausted"):
            self.service.submit_workload(DIGEST, "simulation", "key-3")
        self.service.cancel_job(first["job_id"], "release capacity")
        third = self.service.submit_workload(DIGEST, "simulation", "key-3")
        self.assertEqual(third["status"], "QUEUED")

    def test_invalid_digest_and_workload_are_rejected(self):
        with self.assertRaises(ValueError):
            self.service.submit_workload("not-a-digest", "validation", "key")
        with self.assertRaises(ValueError):
            self.service.submit_workload(DIGEST, "unknown", "key")

    def test_unknown_job_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown job_id"):
            self.service.inspect_job("missing")


if __name__ == "__main__":
    unittest.main()
