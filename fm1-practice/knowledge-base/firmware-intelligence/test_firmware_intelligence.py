import hashlib
import tempfile
import unittest
from pathlib import Path
from firmware_intelligence import plan, rank, score, WEIGHTS

class TestFWI(unittest.TestCase):
    def setUp(self):
        self.data = b"synthetic fixture, not firmware"
        h=hashlib.sha256(self.data).hexdigest()
        self.row=dict(firmware="test", version="1", hardware="virtual",sha256=h,
                      installs=5,rights_verified=True,license="fixture",
                      upstream_url="https://example.org/test",size=len(self.data))
        self.manifest=dict(metric="hub_installs",coverage="complete",source_authorized=True,
                           source_url="https://example.org/rank",observed_at="2026-12-14",
                           firmwares=[self.row])
    def test_bad_ranking(self):
        with self.assertRaises(ValueError):
            rank({**self.manifest,"metric":"stars"})
    def test_rank_limit(self):
        rows=[{**self.row,"firmware":f"test{i}","installs":i} for i in range(12)]
        self.assertEqual([x["installs"] for x in rank({**self.manifest,"firmwares":rows})],list(range(11,1,-1)))
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            rank({**self.manifest,"firmwares":[self.row,self.row]})
    def test_queue(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for x in ("01-ORIGINALS","03-TEST-QUEUE"): (root/x).mkdir()
            p=root/"01-ORIGINALS"/(self.row["sha256"]+".fwsc")
            self.assertEqual(plan(self.manifest,root)[0]["status"],"WAITING_DOWNLOAD")
            p.write_bytes(b"bad")
            self.assertEqual(plan(self.manifest,root)[0]["status"],"BLOCKED_HASH")
            p.write_bytes(self.data)
            a=plan(self.manifest,root); b=plan(self.manifest,root)
            self.assertEqual(a,b); self.assertEqual(a[0]["status"],"QUEUED")
            self.assertEqual(len(list((root/"03-TEST-QUEUE").iterdir())),1)
    def test_score_missing(self):
        self.assertIsNone(score({})["score"])
    def test_score_full(self):
        h="a"*64
        r={k:h for k in ("firmware_sha256","engine_sha256","fixture_sha256")}
        r["metrics"]={k:dict(value=80,status="PASS",repetitions=3,evidence_sha256=h) for k in WEIGHTS}
        self.assertEqual(score(r)["score"],80)
        r["metrics"]["bass"]["value"]=float("nan")
        self.assertIsNone(score(r)["score"])

if __name__=="__main__": unittest.main()
