import unittest
from concurrent.futures import ThreadPoolExecutor
from harness.runtime_scheduler import RuntimeScheduler

class RuntimeSchedulerTests(unittest.TestCase):
    def make(self, **kwargs):
        return RuntimeScheduler(**kwargs)

    def test_global_and_per_tenant_queue_bounds(self):
        s=self.make(max_queued=3,max_queued_per_tenant=2)
        s.submit("a1","A"); s.submit("a2","A")
        with self.assertRaisesRegex(RuntimeError,"tenant A"): s.submit("a3","A")
        s.submit("b1","B")
        with self.assertRaisesRegex(RuntimeError,"global queue"): s.submit("b2","B")

    def test_active_and_cpu_bounds(self):
        s=self.make(max_active=2,cpu_capacity=2)
        s.submit("a1","A",cpu_units=2); s.submit("b1","B")
        self.assertIsNotNone(s.dispatch_next())
        self.assertIsNone(s.dispatch_next())
        self.assertEqual(len(s.snapshot()["active"]),1)
        self.assertEqual(s.snapshot()["reserved_cpu"],2)

    def test_weighted_ticket_cycle_is_two_to_one(self):
        s=self.make(max_active=1,max_queued=6,max_queued_per_tenant=3)
        for tenant,prefix in (("A","a"),("B","b")):
            for i in range(1,4): s.submit(f"{prefix}{i}",tenant)
        order=[]
        for _ in range(3):
            j=s.dispatch_next(); order.append(j["tenant"]); s.complete(j["job_id"],"ok")
        self.assertEqual(order,["A","B","A"])

    def test_empty_tenant_skips_and_uses_idle_capacity(self):
        s=self.make(max_active=1)
        s.submit("a1","A"); s.submit("a2","A")
        self.assertEqual(s.dispatch_next()["job_id"],"a1")
        s.complete("a1","r1")
        self.assertEqual(s.dispatch_next()["job_id"],"a2")

    def test_worker_loss_retries_then_fails_at_attempt_limit(self):
        s=self.make(max_active=1,max_attempts=2)
        s.submit("a1","A"); s.dispatch_next()
        self.assertEqual(s.worker_lost("a1")["status"],"RETRY_WAIT")
        s.requeue_retry("a1"); s.dispatch_next()
        failed=s.worker_lost("a1")
        self.assertEqual(failed["status"],"FAILED")
        self.assertEqual(failed["attempts"],2)

    def test_completion_is_idempotent_and_conflicts_rejected(self):
        s=self.make(max_active=1)
        s.submit("a1","A"); s.dispatch_next()
        first=s.complete("a1","result-1")
        replay=s.complete("a1","result-1")
        self.assertTrue(first["committed"]); self.assertTrue(replay["committed"])
        self.assertEqual(replay["completion_deliveries"],2)
        with self.assertRaisesRegex(ValueError,"conflicting"): s.complete("a1","different")

    def test_cancel_queued_and_reserved_releases_capacity(self):
        s=self.make(max_active=1)
        s.submit("a1","A"); s.submit("b1","B"); s.cancel("a1")
        running=s.dispatch_next()
        self.assertEqual(running["job_id"],"b1")
        self.assertEqual(s.cancel("b1")["status"],"CANCELLED")
        self.assertEqual(s.snapshot()["reserved_cpu"],0)

    def test_paid_work_fails_closed_without_matching_approval(self):
        s=self.make(max_active=1)
        with self.assertRaisesRegex(PermissionError, "requires matching approval"):
            s.submit("p1","A",paid=True,authorization={})
        with self.assertRaisesRegex(ValueError, "unknown job_id"):
            s.inspect("p1")

    def test_paid_work_requires_approval_budget_operation_digest(self):
        s=self.make(max_active=1)
        approval={"approved":True,"budget_authorized":True,"operation":"simulation",
          "approved_operation":"simulation","input_digest":"sha256:abc","approved_digest":"sha256:abc"}
        s.submit("p1","A",paid=True,authorization=approval)
        self.assertEqual(s.dispatch_next()["status"],"SCHEDULER_RESERVED")

    def test_resource_accounting_and_disjoint_queue_active(self):
        s=self.make(max_active=2,max_queued=4,cpu_capacity=2)
        s.submit("a1","A"); s.submit("b1","B")
        s.dispatch_next(); s.dispatch_next()
        snap=s.snapshot()
        self.assertEqual(snap["reserved_cpu"],len(snap["active"]))
        queued={j for ids in snap["queued"].values() for j in ids}
        self.assertFalse(queued.intersection(snap["active"]))

    def test_concurrent_admission_respects_global_and_tenant_bounds(self):
        s=self.make(max_queued=4,max_queued_per_tenant=2)
        def submit(i):
            tenant='A' if i % 2 == 0 else 'B'
            try:
                return s.submit(f'job-{i}',tenant)
            except RuntimeError:
                return None
        with ThreadPoolExecutor(max_workers=20) as pool:
            results=list(pool.map(submit,range(20)))
        accepted=[x for x in results if x is not None]
        self.assertEqual(len(accepted),4)
        snap=s.snapshot()
        self.assertEqual(sum(len(q) for q in snap['queued'].values()),4)
        self.assertEqual(len(snap['queued']['A']),2)
        self.assertEqual(len(snap['queued']['B']),2)

    def test_restart_is_not_durable(self):
        first=self.make(); first.submit("a1","A")
        restarted=self.make()
        with self.assertRaisesRegex(ValueError,"unknown job_id"): restarted.inspect("a1")
        self.assertFalse(restarted.snapshot()["durability"])

if __name__=="__main__":
    unittest.main()
