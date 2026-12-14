"""Synthetic subprocess and real SQLite queue integration; never executes FM1."""
import json
import tempfile
import unittest
from pathlib import Path
from execution_queue import Queue, PIN, sha
from execution_worker import LocalRuntime, run_one, digest

FIXTURE = '''import argparse, hashlib, json
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('request',type=Path); p.add_argument('--root',type=Path,required=True)
p.add_argument('--engine'); p.add_argument('--firmware'); p.add_argument('--trusted-lab',action='store_true'); p.add_argument('--verify-only',action='store_true'); a=p.parse_args()
q=json.loads(a.request.read_bytes()); r=a.root/'receipt.json'
if a.verify_only:
    print(r.read_text())
else:
    a.root.mkdir(); out={k:q[k] for k in ('schema','profile','mode','engine_sha256','subject_sha256')}
    out.update(status='CAPTURE_VERIFIED',request_sha256=hashlib.sha256(a.request.read_bytes()).hexdigest(),capabilities={k:{'status':'CAPTURE_VERIFIED'} for k in q['capabilities']})
    r.write_text(json.dumps(out)); print(json.dumps(out))
'''

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.lab=self.root/'lab'; self.objects=self.root/'objects'; self.runs=self.root/'runs'
        for p in (self.lab,self.objects,self.runs): p.mkdir(mode=0o700)
        (self.lab/'lab_dispatch.py').write_text(FIXTURE)
        engine,subject=b'synthetic engine bytes',b'synthetic firmware bytes'
        for raw in (engine,subject):
            p=self.objects/digest(raw); p.write_bytes(raw); p.chmod(0o400)
        self.request=dict(schema='fixture',profile='fixture',mode='FULL_SYSTEM',engine_sha256=digest(engine),subject_sha256=digest(subject),capabilities=['lcd'])
        self.queue=Queue(self.root/'queue.db',lambda r:{'status':'PLANNED_NOT_EXECUTED','request_sha256':sha(r)},{'screen','fwi-001'})
        self.addCleanup(self.queue.close)
        self.runtime=LocalRuntime(self.lab,self.objects,self.runs,PIN,'0'*64,lambda *a:True)
    def submit(self,consumer='screen',request=None):
        return self.queue.submit(consumer,dict(request_id='pilot',attempt=1,lab_commit=PIN,expires=100,request=self.request if request is None else request),now=1)
    def run_job(self): return run_one(self.queue,self.runtime,lambda *_:True,clock=lambda:2)
    def test_roundtrip_and_duplicate(self):
        self.assertEqual(self.submit(),'pending'); self.assertEqual(self.run_job(),'verified')
        self.assertEqual(self.submit(),'verified'); self.assertIsNone(self.run_job())
        base=next(self.runs.iterdir()); pin=(base/'receipt.sha256').read_text().strip()
        self.assertEqual(pin,digest((base/'capture/receipt.json').read_bytes()))
        self.assertEqual(self.queue.db.execute('SELECT receipt_sha FROM jobs').fetchone()[0],pin)
        self.assertTrue((base/'verification.json').is_file())
    def test_corrupt_input(self):
        p=self.objects/self.request['engine_sha256']; p.chmod(0o600); p.write_bytes(b'wrong'); p.chmod(0o400)
        self.submit(); self.assertEqual(self.run_job(),'blocked'); self.assertEqual(list(self.runs.iterdir()),[])
    def test_preflight_denial(self):
        self.runtime.preflight=lambda *a:False
        self.submit(); self.assertEqual(self.run_job(),'blocked'); self.assertEqual(list(self.runs.iterdir()),[])
    def test_bad_reread_keeps_claim(self):
        (self.lab/'lab_dispatch.py').write_text(FIXTURE.replace('print(r.read_text())',"print('{}')"))
        self.submit()
        with self.assertRaises(ValueError): self.run_job()
        self.assertEqual(self.queue.db.execute('SELECT state FROM jobs').fetchone()[0],'running')
        self.assertIsNone(self.run_job())
    def test_two_consumers_different_requests(self):
        self.submit(); self.submit('fwi-001',dict(self.request,capabilities=['audio']))
        self.assertEqual(self.run_job(),'verified'); self.assertEqual(self.run_job(),'verified')
        self.assertEqual(len(list(self.runs.iterdir())),2)
        self.assertEqual(self.queue.db.execute('SELECT count(DISTINCT receipt_sha) FROM jobs').fetchone()[0],2)

if __name__=='__main__': unittest.main()
