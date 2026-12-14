"""Synthetic transition and verification tests, not emulator runs."""
import unittest
from execution_worker import Blocked, canonical, digest, run_one, validate_reread

class Queue:
    def __init__(self,q):
        self.job=dict(token='claim',expires=100,request_json=canonical(q),request_sha=digest(canonical(q)))
        self.done=[]
    def claim(self,now): return self.job
    def finish(self,*args,**kw): self.done.append((args,kw))

class Runtime:
    def __init__(self,result): self.result=result; self.called=False
    def execute(self,job,q):
        self.called=True
        if isinstance(self.result,Exception): raise self.result
        return self.result

class Tests(unittest.TestCase):
    def setUp(self):
        self.q=dict(schema='v1',profile='fixture',mode='FULL_SYSTEM',engine_sha256='a'*64,subject_sha256='b'*64,capabilities=['lcd'])
        self.r={**self.q,'capabilities':{'lcd':{'status':'CAPTURE_VERIFIED'}},'status':'CAPTURE_VERIFIED','request_sha256':digest(canonical(self.q))}
    def run_job(self,runtime,auth=True,now=1):
        queue=Queue(self.q)
        state=run_one(queue,runtime,lambda *_:auth,clock=lambda:now)
        return state,queue.done
    def test_revoked(self):
        runtime=Runtime('a'*64)
        self.assertEqual(self.run_job(runtime,False)[0],'blocked'); self.assertFalse(runtime.called)
    def test_expired(self):
        runtime=Runtime('a'*64)
        self.assertEqual(self.run_job(runtime,True,100)[0],'blocked'); self.assertFalse(runtime.called)
    def test_verified(self):
        self.assertEqual(self.run_job(Runtime('a'*64)),('verified',[(('claim','verified'),{'receipt_sha':'a'*64})]))
    def test_blocked_error(self):
        self.assertEqual(self.run_job(Runtime(Blocked()))[0],'blocked')
        self.assertEqual(self.run_job(Runtime(None))[0],'error')
    def test_uncertain(self):
        queue=Queue(self.q)
        with self.assertRaises(TimeoutError): run_one(queue,Runtime(TimeoutError()),lambda *_:True,clock=lambda:1)
        self.assertEqual(queue.done,[])
    def test_native_reread(self):
        raw=canonical(self.r)
        self.assertEqual(validate_reread(self.q,raw,self.r),digest(raw))
        with self.assertRaises(ValueError): validate_reread(self.q,raw,{**self.r,'status':'ERROR'})
    def test_wasm_pin(self):
        self.q['mode']=self.r['mode']='HOST_WASM'; self.r['request_sha256']=digest(canonical(self.q))
        raw=canonical(self.r)
        v={k:self.r[k] for k in ('schema','profile','mode','request_sha256')}
        v.update(status='RECEIPT_VERIFIED',receipt_sha256=digest(raw),provenance='PIN_MATCHED_NOT_SIGNED')
        self.assertEqual(validate_reread(self.q,raw,v),digest(raw))
        with self.assertRaises(ValueError): validate_reread(self.q,raw,{**v,'receipt_sha256':'0'*64})
    def test_identity(self):
        with self.assertRaises(ValueError): validate_reread(self.q,canonical({**self.r,'profile':'other'}),self.r)

if __name__=='__main__': unittest.main()
