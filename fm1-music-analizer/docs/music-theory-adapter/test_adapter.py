import tempfile, unittest, subprocess, sys, json, hashlib
from unittest.mock import patch
from pathlib import Path
from adapter import analyze, read_events, parse_events, catalogue, SHA, main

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
    def test_symmetric_ambiguity(self):
        for pcs,roots in [([0,3,6,9],[0,3,6,9]),([0,4,8],[0,4,8])]:
            s=analyze([(60+p,0,1) for p in pcs])['spans'][0]
            self.assertEqual(s['ambiguity'],{'candidate_count':len(roots),'roots':roots,'status':'MULTIPLE_ROOTS'})
            self.assertEqual([x['bass_interval_pc'] for x in s['bass_interpretations']], [(-r)%12 for r in roots])
            self.assertIsNone(s['selected']); self.assertIsNone(s['confidence'])
    def test_inversion_and_abstention(self):
        a=analyze([(64,0,1),(67,0,1),(72,0,1),(60,2,3)])
        s,t=a['spans']; self.assertEqual(s['ambiguity']['status'],'SINGLE_EXACT_MATCH')
        self.assertEqual(s['bass_interpretations'],[{'id':'chord-001','root':0,'bass_interval_pc':4}])
        self.assertEqual(t['ambiguity']['status'],'NO_MATCH'); self.assertEqual(t['bass_interpretations'],[])
        self.assertIsNone(a['selected_key'])
    def test_independent_candidate_records(self):
        a=analyze([(n,t,t+1) for n in (60,64,67) for t in (0,2)])
        a['spans'][0]['candidates'][0]['root']=11
        self.assertEqual(a['spans'][1]['candidates'][0]['root'],0)
    def test_iterator(self):
        events=[(60,0,1),(64,0,1),(67,0,1)]
        self.assertEqual(analyze(iter(events)),analyze(events))
    def test_same_bytes_for_input_digest_and_analysis(self):
        original=b'note,a,b\n60,0,1\n64,0,1\n67,0,1\n'
        changed=b'note,a,b\n61,0,1\n'
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'n.csv'; o=Path(d)/'out.json'; p.write_bytes(original)
            actual=Path.read_bytes; seen=[]
            def read_once(path):
                if path==p:
                    seen.append(path)
                    return original if len(seen)==1 else changed
                return actual(path)
            with patch.object(Path,'read_bytes',read_once), patch.object(sys,'argv',['adapter',str(p),'--pitch','note','--start','a','--end','b','--out',str(o)]):
                main()
            report=json.loads(o.read_text()); self.assertEqual(len(seen),1)
            self.assertEqual(report['input_sha256'],hashlib.sha256(original).hexdigest())
            self.assertEqual(report['input_events'],3)
    def test_catalogue_single_read(self):
        from adapter import CAT
        original=CAT.read_bytes(); actual=Path.read_bytes; seen=[]
        def read_once(path):
            if path==CAT:
                seen.append(path)
                return original if len(seen)==1 else b'{}'
            return actual(path)
        with patch.object(Path,'read_bytes',read_once):
            self.assertEqual(len(catalogue()['chords']),89)
        self.assertEqual(len(seen),1)
    def test_bom_and_crlf(self):
        raw=b'\xef\xbb\xbfnote,a,b\r\n60,0,1\r\n'
        self.assertEqual(parse_events(raw,'note','a','b'),[(60,0.0,1.0)])
if __name__=='__main__': unittest.main(verbosity=2)
