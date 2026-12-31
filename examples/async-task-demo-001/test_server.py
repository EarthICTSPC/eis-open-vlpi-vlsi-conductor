import hashlib, json, tempfile, threading, time, unittest, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from server import Handler, Service

class AsyncDemoTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.db=self.tmp.name+'/tasks.sqlite3'
        self.service=Service(self.db,worker_delay=0.02)
        self.http=ThreadingHTTPServer(('127.0.0.1',0),Handler); self.http.service=self.service
        self.thread=threading.Thread(target=self.http.serve_forever,daemon=True); self.thread.start()
        self.base=f'http://127.0.0.1:{self.http.server_port}'
    def tearDown(self):
        self.http.shutdown(); self.http.server_close(); self.service.close(); self.thread.join(timeout=1); self.tmp.cleanup()
    def request(self,path,method='GET',body=None):
        data=json.dumps(body).encode() if body is not None else None
        req=urllib.request.Request(self.base+path,data=data,method=method,headers={'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=3) as r: return r.status,json.loads(r.read())
        except urllib.error.HTTPError as e: return e.code,json.loads(e.read())
    def wait_completed(self,tid):
        for _ in range(200):
            _,d=self.request('/tasks/'+tid)
            if d['status'] in ('completed','failed'): return d
            time.sleep(.01)
        self.fail('task did not reach terminal state')
    def test_submit_poll_retrieve_result(self):
        status,ack=self.request('/tasks','POST',{'eis_task_id':'EIS-DEMO-1','idempotency_key':'k1','operation':'sha256_text','input':'aloha'})
        self.assertEqual(status,202); self.assertEqual(ack['status'],'queued')
        final=self.wait_completed(ack['service_task_id']); self.assertEqual(final['status'],'completed')
        status,result=self.request(ack['result_url']); self.assertEqual(status,200)
        self.assertEqual(result['result']['sha256'],hashlib.sha256(b'aloha').hexdigest())
    def test_idempotent_duplicate_returns_same_task(self):
        _,a=self.request('/tasks','POST',{'eis_task_id':'EIS-DEMO-2','idempotency_key':'same','operation':'sha256_text','input':'x'})
        status,b=self.request('/tasks','POST',{'eis_task_id':'EIS-DEMO-2','idempotency_key':'same','operation':'sha256_text','input':'x'})
        self.assertEqual(status,200); self.assertEqual(a['service_task_id'],b['service_task_id']); self.assertFalse(b['created'])
    def test_idempotency_key_reuse_with_different_payload_is_rejected(self):
        _,a=self.request('/tasks','POST',{'eis_task_id':'EIS-DEMO-3','idempotency_key':'conflict','operation':'sha256_text','input':'first'})
        status,b=self.request('/tasks','POST',{'eis_task_id':'EIS-DEMO-3','idempotency_key':'conflict','operation':'sha256_text','input':'different'})
        self.assertEqual(status,400); self.assertEqual(b['error'],'idempotency_key_conflict')
        self.assertTrue(a['service_task_id'])
    def test_event_history_is_retrievable(self):
        _,a=self.request('/tasks','POST',{'eis_task_id':'EIS-DEMO-4','idempotency_key':'events','operation':'sha256_text','input':'evidence'})
        self.wait_completed(a['service_task_id']); _,r=self.request('/tasks/'+a['service_task_id']+'/events')
        kinds=[e['event_type'] for e in r['events']]
        self.assertEqual(kinds[0],'SUBMITTED'); self.assertIn('WORKING',kinds); self.assertIn('COMPLETED',kinds)
    def test_restart_requeues_interrupted_work(self):
        row,_=self.service.store.submit('recover','EIS-DEMO-RECOVER','sha256_text','restart')
        with self.service.store.connection() as con:
            con.execute("UPDATE tasks SET status='working' WHERE task_id=?",(row['task_id'],))
        self.service.close()
        recovered=Service(self.db,worker_delay=0.02)
        try:
            self.assertEqual(recovered.recovered,1)
            for _ in range(200):
                d=recovered.store.get(row['task_id'])
                if d['status']=='completed': break
                time.sleep(.01)
            self.assertEqual(d['status'],'completed')
            kinds=[e['event_type'] for e in recovered.store.events(row['task_id'])]
            self.assertIn('RECOVERED_TO_QUEUE',kinds)
        finally: recovered.close()

if __name__=='__main__': unittest.main(verbosity=2)
