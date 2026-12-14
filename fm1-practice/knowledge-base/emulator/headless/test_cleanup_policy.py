import copy
import unittest
from cleanup_policy import evaluate


class Tests(unittest.TestCase):
    def setUp(self):
        self.record = dict(schema='fm1.cleanup.evidence/v1', request_sha256='a'*64,
                           receipt_sha256='b'*64, artifact_sha256='c'*64,
                           run_id=1, run_attempt=1, artifact_id=2, run_terminal=True,
                           capture_verified=True, archive={p:dict(readback_verified=True,
                           artifact_sha256='c'*64) for p in ('drive','dropbox')},
                           ack=dict(authorized_consumer=True, request_sha256='a'*64,
                                    receipt_sha256='b'*64, artifact_sha256='c'*64))

    def keep(self, record):
        self.assertEqual(evaluate(record), dict(status='KEEP', delete_artifact_ids=[], delete_logs=False))

    def test_exact(self):
        self.assertEqual(evaluate(self.record), dict(status='ELIGIBLE_FOR_REVIEW', run_id=1,
                         run_attempt=1, delete_artifact_ids=[2], delete_logs=False))

    def test_missing_replica(self):
        del self.record['archive']['dropbox']; self.keep(self.record)

    def test_bad_replica(self):
        self.record['archive']['drive']['artifact_sha256']='d'*64; self.keep(self.record)

    def test_no_readback(self):
        self.record['archive']['dropbox']['readback_verified']=False; self.keep(self.record)

    def test_no_ack(self):
        self.record['ack']['authorized_consumer']=False; self.keep(self.record)

    def test_wrong_ack(self):
        self.record['ack']['receipt_sha256']='d'*64; self.keep(self.record)

    def test_live(self):
        self.record['run_terminal']=False; self.keep(self.record)

    def test_unverified(self):
        self.record['capture_verified']=False; self.keep(self.record)

    def test_malformed(self):
        for key,value in [('artifact_id',True),('run_attempt',0),('ack',None),('archive',[]),('receipt_sha256','bad')]:
            rec=copy.deepcopy(self.record); rec[key]=value; self.keep(rec)

    def test_unexpected(self):
        self.record['delete_all']=True; self.keep(self.record)

if __name__ == '__main__': unittest.main()
