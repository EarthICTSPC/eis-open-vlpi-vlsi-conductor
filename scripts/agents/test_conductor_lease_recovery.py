"""Deterministic failure and authority tests for lease recovery."""
import multiprocessing as mp, os, tempfile, unittest
from pathlib import Path
from conductor_durable import ConductorError
from conductor_lease_recovery import LeaseRecoveryConductor

class FakeClock:
    def __init__(self): self.now=1000.0
    def __call__(self): return self.now
    def advance(self,seconds): self.now+=seconds

def acquire_then_crash(database):
    store=LeaseRecoveryConductor(database,clock=lambda:1000.0)
    store.acquire_lease('T-LEASE','A-CRASH','worker-crash',5)
    os._exit(23)

class LeaseRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.db=str(Path(self.temp.name)/'conductor.sqlite3')
        self.clock=FakeClock()
        self.store=LeaseRecoveryConductor(self.db,clock=self.clock)
        self.store.create_task('T-LEASE',1)
    def tearDown(self): self.temp.cleanup()

    def test_generation_increases_and_stale_worker_is_fenced(self):
        g1=self.store.acquire_lease('T-LEASE','A1','old',5)
        with self.assertRaisesRegex(ConductorError,'stale or unknown fencing'):
            self.store.heartbeat('T-LEASE','A1',g1+1,5)
        self.clock.advance(6)
        self.assertEqual(len(self.store.recover_expired('T-LEASE')),1)
        g2=self.store.acquire_lease('T-LEASE','A2','new',5)
        self.assertGreater(g2,g1)
        with self.assertRaisesRegex(ConductorError,'expired, cancelled, or closed'):
            self.store.record_result_fenced('T-LEASE','A1',g1,{'status':'SUCCEEDED'})
        self.assertEqual(self.store.record_result_fenced('T-LEASE','A2',g2,
                         {'status':'SUCCEEDED'}),'RESULT_RECORDED')

    def test_heartbeat_renews_only_current_live_lease(self):
        gen=self.store.acquire_lease('T-LEASE','A1','worker',5)
        self.clock.advance(4)
        self.assertEqual(self.store.heartbeat('T-LEASE','A1',gen,10),1014.0)
        with self.assertRaisesRegex(ConductorError,'stale or unknown fencing'):
            self.store.heartbeat('T-LEASE','A1',gen+1,10)
        self.clock.advance(11)
        with self.assertRaisesRegex(ConductorError,'not renewable'):
            self.store.heartbeat('T-LEASE','A1',gen,10)
        self.assertEqual(self.store.lease_snapshot('T-LEASE')[0]['status'],'EXPIRED')

    def test_cancellation_is_durable_and_blocks_result(self):
        gen=self.store.acquire_lease('T-LEASE','A1','worker',20)
        self.assertEqual(self.store.request_cancel('T-LEASE','A1'),'CANCEL_REQUESTED')
        with self.assertRaisesRegex(ConductorError,'expired, cancelled, or closed'):
            self.store.record_result_fenced('T-LEASE','A1',gen,{'status':'SUCCEEDED'})
        self.assertEqual(self.store.request_cancel('T-LEASE','A1'),'DUPLICATE_NOOP')
        self.assertEqual(self.store.acknowledge_cancel('T-LEASE','A1',gen),'CANCELLED')
        self.assertEqual(self.store.acknowledge_cancel('T-LEASE','A1',gen),'DUPLICATE_NOOP')

    def test_result_committed_first_wins_cancellation_race(self):
        gen=self.store.acquire_lease('T-LEASE','A1','worker',20)
        self.store.record_result_fenced('T-LEASE','A1',gen,{'status':'SUCCEEDED'})
        with self.assertRaisesRegex(ConductorError,'cancellation lost the race'):
            self.store.request_cancel('T-LEASE','A1')

    def test_expiry_survives_database_reopen_without_automatic_retry(self):
        self.store.acquire_lease('T-LEASE','A1','crashed-worker',3)
        self.clock.advance(4)
        reopened=LeaseRecoveryConductor(self.db,clock=self.clock)
        self.assertEqual(reopened.recover_expired('T-LEASE')[0]['attempt_id'],'A1')
        self.assertEqual(reopened.lease_snapshot('T-LEASE')[0]['status'],'EXPIRED')
        self.assertEqual(len(reopened.lease_snapshot('T-LEASE')),1)

    def test_worker_process_crash_leaves_recoverable_expiring_lease(self):
        process=mp.Process(target=acquire_then_crash,args=(self.db,))
        process.start(); process.join(timeout=10)
        self.assertEqual(process.exitcode,23)
        self.clock.advance(6)
        reopened=LeaseRecoveryConductor(self.db,clock=self.clock)
        recovered=reopened.recover_expired('T-LEASE')
        self.assertEqual(recovered[0]['attempt_id'],'A-CRASH')
        self.assertEqual(reopened.lease_snapshot('T-LEASE')[0]['status'],'EXPIRED')

    def test_transaction_failure_rolls_back_attempt_and_lease(self):
        original=self.store._event
        def fail(*args,**kwargs): raise RuntimeError('injected failure')
        self.store._event=fail
        with self.assertRaisesRegex(RuntimeError,'injected failure'):
            self.store.acquire_lease('T-LEASE','A1','worker',5)
        self.store._event=original
        self.assertEqual(self.store.lease_snapshot('T-LEASE'),[])
        with self.store._connect() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts WHERE task_id='T-LEASE'").fetchone()[0],0)

    def test_duplicate_result_is_idempotent_only_for_same_attempt_and_payload(self):
        gen=self.store.acquire_lease('T-LEASE','A1','worker',20)
        result={'status':'SUCCEEDED','value':3}
        self.assertEqual(self.store.record_result_fenced('T-LEASE','A1',gen,result),'RESULT_RECORDED')
        self.assertEqual(self.store.record_result_fenced('T-LEASE','A1',gen,result),'DUPLICATE_NOOP')
        with self.assertRaisesRegex(ConductorError,'conflicting duplicate'):
            self.store.record_result_fenced('T-LEASE','A1',gen,{'status':'SUCCEEDED','value':4})

if __name__=='__main__': unittest.main(verbosity=2)
