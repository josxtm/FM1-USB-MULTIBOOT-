import tempfile, unittest, subprocess, sys, json
from pathlib import Path
from adapter import analyze, read_events, catalogue, SHA

class Tests(unittest.TestCase):
    def test_major(self):
        s=analyze([(60,0,1),(64,0,1),(67,0,1)])['spans'][0]
        self.assertIn({'id':'chord-001','root':0,'missing':0},s['candidates']); self.assertIsNone(s['selected']); self.assertIsNone(s['confidence'])
    def test_minor_and_inversion(self):
        s=analyze([(63,0,1),(67,0,1),(72,0,1)])['spans'][0]; self.assertEqual(s['bass_pc'],3); self.assertTrue(any(x['root']==0 and x['id']=='chord-002' for x in s['candidates']))
    def test_monophonic(self):
        a=analyze([(60,0,1),(64,1,2),(67,2,3)]); self.assertTrue(all(not s['candidates'] for s in a['spans'])); self.assertIsNone(a['selected_key'])
    def test_duplicate_octaves(self):
        a=analyze([(60,0,2),(72,0,1),(60,.5,1.5)]); self.assertEqual(a['pitch_class_duration_seconds'][0],2); self.assertEqual(len(a['spans']),1)
    def test_boundary_and_gap(self):
        a=analyze([(60,0,1),(64,0,1),(67,0,1),(62,2,3),(65,2,3),(69,2,3)]); self.assertEqual([(s['start'],s['end']) for s in a['spans']],[(0,1),(2,3)])
    def test_short(self):
        self.assertFalse(analyze([(60,0,.01),(64,0,.01),(67,0,.01)])['spans'][0]['candidates'])
    def test_empty(self):
        a=analyze([]); self.assertEqual(a['spans'],[]); self.assertEqual(a['compatible_scales'],[])
    def test_scale_compatibility(self):
        a=analyze([(60+n,i,i+1) for i,n in enumerate([0,2,4,5,7,9,11])]); self.assertTrue(a['compatible_scales']); self.assertIsNone(a['selected_key'])
    def test_invalid(self):
        for e in [[(128,0,1)],[(60,1,0)],[(60,0,float('nan'))],[(True,0,1)]]:
            with self.assertRaises(ValueError): analyze(e)
    def test_cli_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'n.csv'; o=Path(d)/'out.json'; p.write_text('note,a,b\n60,0,1\n64,0,1\n67,0,1\n'); original=p.read_bytes()
            cmd=[sys.executable,str(Path(__file__).with_name('adapter.py')),str(p),'--pitch','note','--start','a','--end','b','--out',str(o)]
            subprocess.run(cmd,check=True); self.assertEqual(json.loads(o.read_text())['catalog_sha256'],SHA); self.assertEqual(p.read_bytes(),original); self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            with self.assertRaises(ValueError): read_events(p,'bad','a','b')
    def test_transposition_major_all_roots(self):
        for r in range(12):
            s=analyze([(60+r+n,0,1) for n in [0,4,7]])['spans'][0]; self.assertIn({'id':'chord-001','root':r,'missing':0},s['candidates'])
if __name__=='__main__': unittest.main(verbosity=2)
