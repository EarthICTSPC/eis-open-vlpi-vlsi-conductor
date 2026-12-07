import unittest
from concurrent.futures import ThreadPoolExecutor

from harness.conductor_coordinator import ConductorCoordinator, TrustedPrincipal
from harness.runtime_scheduler import RuntimeScheduler

DIGEST = "sha256:" + "a" * 64
PRINCIPAL_A = TrustedPrincipal("test-issuer", "subject-a", "A")
PRINCIPAL_B = TrustedPrincipal("test-issuer", "subject-b", "B")


class CoordinatorIntegrationTests(unittest.TestCase):
    def make(self, *, capacity=4, policy_resolver=None):
        scheduler = RuntimeScheduler(max_active=2, max_queued=capacity,
                                     max_queued_per_tenant=capacity, cpu_capacity=2)
        return ConductorCoordinator(scheduler, policy_resolver=policy_resolver), scheduler

    def test_submit_creates_one_canonical_coordinator_and_scheduler_record(self):
        c, s = self.make()
        job = c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A)
        self.assertEqual(job["job_id"], "EIS-JOB-000001")
        self.assertEqual(s.inspect(job["job_id"])["job_id"], job["job_id"])
        self.assertEqual(c.debug_counts(), {"jobs": 1, "idempotency_records": 1})

    def test_same_request_replay_does_not_resubmit_scheduler_job(self):
        c, s = self.make()
        first = c.submit_workload(DIGEST, "validation", "same", principal=PRINCIPAL_A)
        replay = c.submit_workload(DIGEST, "validation", "same", principal=PRINCIPAL_A)
        self.assertEqual(first["job_id"], replay["job_id"])
        self.assertTrue(replay["idempotent_replay"])
        self.assertEqual(len(s.jobs), 1)

    def test_same_key_changed_manifest_workload_or_tenant_is_rejected(self):
        c, _ = self.make()
        c.submit_workload(DIGEST, "validation", "same", principal=PRINCIPAL_A)
        with self.assertRaisesRegex(ValueError, "different request"):
            c.submit_workload("sha256:" + "b" * 64, "validation", "same", principal=PRINCIPAL_A)
        with self.assertRaisesRegex(ValueError, "different request"):
            c.submit_workload(DIGEST, "simulation", "same", principal=PRINCIPAL_A)
        with self.assertRaisesRegex(ValueError, "different request"):
            c.submit_workload(DIGEST, "validation", "same", principal=PRINCIPAL_B)

    def test_capacity_rejection_leaves_no_coordinator_record(self):
        c, _ = self.make(capacity=1)
        c.submit_workload(DIGEST, "validation", "first", principal=PRINCIPAL_A)
        with self.assertRaisesRegex(RuntimeError, "queue capacity exhausted"):
            c.submit_workload(DIGEST, "validation", "second", principal=PRINCIPAL_A)
        self.assertEqual(c.debug_counts(), {"jobs": 1, "idempotency_records": 1})

    def test_same_key_changed_resource_profile_is_rejected(self):
        profile = {"cpu_units": 1, "paid": False, "authorization": {}}
        def policy(_digest, _workload, _tenant):
            return dict(profile)
        c, _ = self.make(policy_resolver=policy)
        c.submit_workload(DIGEST, "validation", "same-profile-key", principal=PRINCIPAL_A)
        profile["cpu_units"] = 2
        with self.assertRaisesRegex(ValueError, "different request"):
            c.submit_workload(DIGEST, "validation", "same-profile-key", principal=PRINCIPAL_A)

    def test_same_key_changed_paid_approval_binding_is_rejected(self):
        approval = {"approved": True, "budget_authorized": True, "operation": "simulation",
                    "approved_operation": "simulation", "input_digest": DIGEST, "approved_digest": DIGEST}
        def policy(_digest, _workload, _tenant):
            return {"cpu_units": 1, "paid": True, "authorization": dict(approval)}
        c, _ = self.make(policy_resolver=policy)
        c.submit_workload(DIGEST, "simulation", "same-approval-key", principal=PRINCIPAL_A)
        approval["approved_operation"] = "layout_export"
        with self.assertRaisesRegex(ValueError, "different request"):
            c.submit_workload(DIGEST, "simulation", "same-approval-key", principal=PRINCIPAL_A)

    def test_missing_or_untrusted_principal_fails_closed(self):
        c, _ = self.make()
        with self.assertRaisesRegex(PermissionError, "trusted authenticated principal"):
            c.submit_workload(DIGEST, "validation", "k1", principal=None)
        untrusted = TrustedPrincipal("issuer", "subject", "A", authenticated=False)
        with self.assertRaisesRegex(PermissionError, "trusted authenticated principal"):
            c.submit_workload(DIGEST, "validation", "k2", principal=untrusted)
        self.assertEqual(c.debug_counts(), {"jobs": 0, "idempotency_records": 0})

    def test_request_body_cannot_supply_tenant_identity(self):
        c, _ = self.make()
        # tenant_id is not an accepted request argument; the principal controls it.
        with self.assertRaises(TypeError):
            c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A, tenant_id="B")
        job = c.submit_workload(DIGEST, "validation", "k2", principal=PRINCIPAL_A)
        self.assertEqual(job["tenant_id"], "A")

    def test_paid_authorization_fails_before_scheduler_admission(self):
        def policy(_digest, _workload, _tenant):
            return {"cpu_units": 1, "paid": True, "authorization": {}}
        c, s = self.make(policy_resolver=policy)
        with self.assertRaisesRegex(PermissionError, "requires matching approval"):
            c.submit_workload(DIGEST, "simulation", "paid", principal=PRINCIPAL_A)
        self.assertEqual(c.debug_counts(), {"jobs": 0, "idempotency_records": 0})
        self.assertEqual(len(s.jobs), 0)

    def test_paid_authorization_binding_is_accepted_when_all_fields_match(self):
        approval = {"approved": True, "budget_authorized": True, "operation": "simulation",
                    "approved_operation": "simulation", "input_digest": DIGEST, "approved_digest": DIGEST}
        def policy(_digest, _workload, _tenant):
            return {"cpu_units": 1, "paid": True, "authorization": approval}
        c, s = self.make(policy_resolver=policy)
        job = c.submit_workload(DIGEST, "simulation", "paid", principal=PRINCIPAL_A)
        self.assertEqual(s.inspect(job["job_id"])["status"], "QUEUED")

    def test_reservation_projection_never_claims_execution(self):
        c, _ = self.make()
        queued = c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A)
        reserved = c.dispatch_next()
        self.assertEqual(reserved["job_id"], queued["job_id"])
        self.assertEqual(reserved["status"], "SCHEDULER_RESERVED")
        self.assertTrue(reserved["scheduler_assigned"])
        self.assertFalse(reserved["execution_performed"])

    def test_cancel_queued_and_reserved_releases_capacity_once(self):
        c, s = self.make(capacity=2)
        queued = c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A)
        first = c.cancel_job(queued["job_id"], "operator request")
        again = c.cancel_job(queued["job_id"], "repeat request")
        self.assertEqual(first["status"], "CANCELLED")
        self.assertEqual(again["status"], "CANCELLED")
        reserved = c.submit_workload(DIGEST, "validation", "k2", principal=PRINCIPAL_A)
        c.dispatch_next()
        cancelled = c.cancel_job(reserved["job_id"], "operator request")
        self.assertEqual(cancelled["status"], "CANCELLED")
        self.assertEqual(s.snapshot()["reserved_cpu"], 0)

    def test_retry_wait_cancellation_is_explicitly_unsupported(self):
        c, _ = self.make()
        job = c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A)
        c.dispatch_next()
        c.scheduler.worker_lost(job["job_id"])
        with self.assertRaisesRegex(ValueError, "retry-wait cancellation is unsupported"):
            c.cancel_job(job["job_id"], "cancel")

    def test_evidence_receipt_is_admission_only(self):
        c, _ = self.make()
        job = c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A)
        receipt = c.retrieve_evidence(job["job_id"])
        self.assertEqual(receipt["evidence_kind"], "scheduler_admission_receipt")
        self.assertFalse(receipt["execution_performed"])
        self.assertFalse(receipt["simulation_performed"])
        self.assertFalse(receipt["physical_qualification"])
        self.assertFalse(receipt["durability"])

    def test_concurrent_submissions_respect_scheduler_capacity_and_idempotency(self):
        c, s = self.make(capacity=4)
        def submit(i):
            try:
                return c.submit_workload(DIGEST, "validation", f"key-{i}", principal=PRINCIPAL_A)
            except RuntimeError:
                return None
        with ThreadPoolExecutor(max_workers=20) as pool:
            results = list(pool.map(submit, range(20)))
        admitted = [r for r in results if r is not None]
        self.assertEqual(len(admitted), 4)
        self.assertEqual(len(s.jobs), 4)
        self.assertEqual(c.debug_counts(), {"jobs": 4, "idempotency_records": 4})

    def test_restart_loses_coordinator_and_scheduler_state(self):
        c, _ = self.make()
        job = c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A)
        restarted, _ = self.make()
        with self.assertRaisesRegex(ValueError, "unknown job_id"):
            restarted.inspect_job(job["job_id"])
        self.assertFalse(restarted.scheduler.snapshot()["durability"])

    def test_coordinator_commit_failure_compensates_scheduler_admission(self):
        class FailingCoordinator(ConductorCoordinator):
            def _commit_record(self, job_id, record, key, fingerprint):
                self._jobs[job_id] = record
                raise RuntimeError("injected partial coordinator commit failure")
        scheduler = RuntimeScheduler(max_queued=2, max_queued_per_tenant=2)
        c = FailingCoordinator(scheduler)
        with self.assertRaisesRegex(RuntimeError, "scheduler admission compensated"):
            c.submit_workload(DIGEST, "validation", "k1", principal=PRINCIPAL_A)
        self.assertEqual(c.debug_counts(), {"jobs": 0, "idempotency_records": 0})
        self.assertEqual(scheduler.snapshot()["queued"]["A"], [])
        self.assertEqual(scheduler.inspect("EIS-JOB-000001")["status"], "CANCELLED")


if __name__ == "__main__":
    unittest.main()
