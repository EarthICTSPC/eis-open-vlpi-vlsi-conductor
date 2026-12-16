"""Acceptance tests for the EIS Conductor reference semantics."""
import asyncio
import unittest

from conductor_reference import ProtocolError, ReferenceConductor, Task


class ConductorAcceptanceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.conductor = ReferenceConductor()

    async def test_two_workers_overlap_within_declared_concurrency(self):
        await self.conductor.register(Task("T-CONCURRENT", max_concurrency=2))
        await self.conductor.acquire_attempt("T-CONCURRENT", "A1")
        await self.conductor.acquire_attempt("T-CONCURRENT", "A2")

        both_entered = 0
        both_entered_lock = asyncio.Lock()
        barrier = asyncio.Event()

        async def worker(attempt_id):
            nonlocal both_entered
            async with both_entered_lock:
                both_entered += 1
                if both_entered == 2:
                    barrier.set()
            await asyncio.wait_for(barrier.wait(), timeout=2)
            return await self.conductor.submit_result(
                "T-CONCURRENT", attempt_id,
                {"status": "INCONCLUSIVE", "worker": attempt_id}
            )

        results = await asyncio.gather(worker("A1"), worker("A2"))
        self.assertEqual(results, ["RESULT_RECORDED", "RESULT_RECORDED"])
        state = await self.conductor.snapshot("T-CONCURRENT")
        self.assertEqual(state["result_attempts"], ["A1", "A2"])
        self.assertEqual(state["active_attempts"], [])

    async def test_concurrency_limit_is_enforced(self):
        await self.conductor.register(Task("T-LIMIT", max_concurrency=1))
        await self.conductor.acquire_attempt("T-LIMIT", "A1")
        with self.assertRaisesRegex(ProtocolError, "concurrency budget"):
            await self.conductor.acquire_attempt("T-LIMIT", "A2")

    async def test_duplicate_result_delivery_is_exactly_once(self):
        await self.conductor.register(Task("T-IDEMPOTENT", max_concurrency=1))
        await self.conductor.acquire_attempt("T-IDEMPOTENT", "A1")
        result = {"status": "SUCCEEDED", "acceptance_pass": True, "digest": "fixture"}
        first = await self.conductor.submit_result("T-IDEMPOTENT", "A1", result)
        second = await self.conductor.submit_result("T-IDEMPOTENT", "A1", result)
        self.assertEqual(first, "RESULT_RECORDED")
        self.assertEqual(second, "DUPLICATE_NOOP")
        state = await self.conductor.snapshot("T-IDEMPOTENT")
        self.assertFalse(state["accepted"], "worker-reported success must not self-accept")
        decision = await self.conductor.evaluate_acceptance(
            "T-IDEMPOTENT", "A1", "deterministic-fixture-evaluator", True
        )
        self.assertEqual(decision, "ACCEPT")
        state = await self.conductor.snapshot("T-IDEMPOTENT")
        self.assertTrue(state["accepted"])
        self.assertEqual(state["result_attempts"], ["A1"])

    async def test_conflicting_duplicate_result_is_rejected(self):
        await self.conductor.register(Task("T-CONFLICT", max_concurrency=1))
        await self.conductor.acquire_attempt("T-CONFLICT", "A1")
        await self.conductor.submit_result(
            "T-CONFLICT", "A1", {"status": "INCONCLUSIVE", "value": 1}
        )
        with self.assertRaisesRegex(ProtocolError, "conflicting result"):
            await self.conductor.submit_result(
                "T-CONFLICT", "A1", {"status": "INCONCLUSIVE", "value": 2}
            )

    async def test_side_effect_idempotency_key_prevents_duplicate_execution(self):
        key = "publish:artifact:sha256:fixture"
        first, second = await asyncio.gather(
            self.conductor.perform_side_effect_once(key),
            self.conductor.perform_side_effect_once(key),
        )
        self.assertEqual(sorted([first, second]), [False, True])

    async def test_result_from_unleased_worker_is_rejected(self):
        await self.conductor.register(Task("T-UNLEASED", max_concurrency=1))
        with self.assertRaisesRegex(ProtocolError, "unleased attempt"):
            await self.conductor.submit_result(
                "T-UNLEASED", "NO-LEASE",
                {"status": "SUCCEEDED", "acceptance_pass": True}
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
