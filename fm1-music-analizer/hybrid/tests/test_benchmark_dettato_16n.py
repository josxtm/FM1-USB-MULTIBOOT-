import json, tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from benchmark_dettato_16n import compare

class Compare16NTests(unittest.TestCase):
 def test_parity_and_effective_limit(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a';b=Path(d)/'b'; base={'exit_code':0,'wav_sha256':'x','model_manifest_sha256':'y','member_sha256':{'events.json':'z'}}
   a.write_text(json.dumps(dict(base,mode='stock',cgroup_peak=4*1024**3)))
   b.write_text(json.dumps(dict(base,mode='mapped',cgroup_peak=2*1024**3)))
   result=compare(a,b);self.assertTrue(result['equal_members']);self.assertTrue(result['target_met']);self.assertTrue(result['effective_reduction_observed'])
   b.write_text(json.dumps(dict(base,mode='mapped',cgroup_peak=3*1024**3,member_sha256={'events.json':'different'})))
   with self.assertRaisesRegex(ValueError,'paridad'):compare(a,b)
 def test_rejects_unmatched_input_or_incomplete_run(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a';b=Path(d)/'b';base={'exit_code':0,'wav_sha256':'x','model_manifest_sha256':'y','member_sha256':{},'cgroup_peak':2}
   a.write_text(json.dumps(dict(base,mode='stock')));b.write_text(json.dumps(dict(base,mode='mapped',wav_sha256='different')))
   with self.assertRaisesRegex(ValueError,'entrada'):compare(a,b)
   b.write_text(json.dumps(dict(base,mode='mapped',exit_code=1)))
   with self.assertRaisesRegex(ValueError,'incompleta'):compare(a,b)
