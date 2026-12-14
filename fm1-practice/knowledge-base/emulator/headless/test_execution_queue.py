"""Synthetic queue tests; no engine or real receipt is produced."""
import tempfile
import unittest
from pathlib import Path
from execution_queue import Queue, PIN, sha


def fixture_plan(request):
    if set(request) != {'fixture'}:
        raise ValueError('fixture invalid')
    return {'status':'PLANNED_NOT_EXECUTED','request_sha256':sha(request)}


class TestQueue(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)/'queue.db'
        self.q = self.open()
        self.e = dict(request_id='pilot',attempt=1,lab_commit=PIN,expires=100,request={'fixture':1})

    def open(self):
        return Queue(self.path,fixture_plan,{'fwi-001','screen'})

    def tearDown(self):
        self.q.close()
        self.tmp.cleanup()

    def test_duplicate_and_conflict(self):
        self.assertEqual(self.q.submit('fwi-001',self.e,now=1),'pending')
        self.assertEqual(self.q.submit('fwi-001',self.e,now=2),'pending')
        for change in (dict(request={'fixture':2}),dict(expires=99)):
            with self.assertRaises(ValueError):
                self.q.submit('fwi-001',dict(self.e,**change),now=2)
        self.assertIsNotNone(self.q.claim(now=3))
        self.assertIsNone(self.q.claim(now=3))

    def test_principal_pin_and_schema(self):
        for principal,change in [('stranger',{}),('screen',{'lab_commit':'0'*40}),('screen',{'request':{}}),('screen',{'attempt':2}),('screen',{'expires':1})]:
            with self.assertRaises(ValueError):
                self.q.submit(principal,dict(self.e,**change),now=1)

    def test_two_consumers_and_single_claim(self):
        for p in ('fwi-001','screen'):
            self.q.submit(p,self.e,now=1)
        second = self.open()
        try:
            first = self.q.claim(now=2)
            self.assertIsNone(second.claim(now=2))
            self.q.finish(first['token'],'blocked')
            self.assertEqual(second.claim(now=3)['consumer'],'screen')
        finally:
            second.close()

    def test_expiry(self):
        self.q.submit('screen',self.e,now=1)
        self.assertIsNone(self.q.claim(now=100))
        self.assertEqual(self.q.db.execute('SELECT state FROM jobs').fetchone()[0],'expired')

    def test_restart_no_automatic_replay(self):
        self.q.submit('screen',self.e,now=1)
        job = self.q.claim(now=2)
        self.q.close()
        self.q = self.open()
        self.assertIsNone(self.q.claim(now=1000))
        with self.assertRaises(ValueError):
            self.q.interrupt(job['token'])
        self.q.interrupt(job['token'],worker_confirmed_stopped=True)
        self.assertIsNone(self.q.claim(now=1000))
        repeat = dict(self.e,attempt=2,expires=2000)
        with self.assertRaises(ValueError):
            self.q.submit('screen',repeat,now=1000)
        self.q.submit('screen',repeat,now=1000,allow_repeat=True)
        self.assertEqual(self.q.claim(now=1001)['attempt'],2)

    def test_terminal_receipt_and_stale_claim(self):
        self.q.submit('screen',self.e,now=1)
        job = self.q.claim(now=2)
        with self.assertRaises(ValueError):
            self.q.finish(job['token'],'verified')
        with self.assertRaises(ValueError):
            self.q.finish('unknown','error')
        # Synthetic hash tests the transition only, not a real receipt.
        self.q.finish(job['token'],'verified',receipt_sha='a'*64)
        with self.assertRaises(ValueError):
            self.q.finish(job['token'],'error')
        self.assertEqual(self.q.submit('screen',self.e,now=3),'verified')


if __name__ == '__main__':
    unittest.main()
