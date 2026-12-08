import json, subprocess, unittest
from pathlib import Path
from build_catalog import build
from engine import load, transpose, voicing, recognize, pitch_classes

HERE = Path(__file__).resolve().parent

class CoreTests(unittest.TestCase):
    def test_catalogue(self):
        c=load(); self.assertEqual(c,build()); self.assertEqual([len(c[k]) for k in ('chords','scales')],[89,67]); self.assertEqual(len({e['id'] for k in ('chords','scales') for e in c[k]}),156)
        self.assertEqual([len({tuple(e['pitch_classes']) for e in c[k]}) for k in ('chords','scales')],[82,67])
    def test_transpositions_and_voicings(self):
        c=load(); count=0
        for k in ('chords','scales'):
            for e in c[k]:
                for r in range(12):
                    expected=sorted({(r+n)%12 for n in e['semitones']}); self.assertEqual(transpose(e,r),expected)
                    for inv in range(len(e['semitones'])):
                        v=voicing(e,r,inv); self.assertEqual(pitch_classes(v),expected); self.assertEqual(v,sorted(v)); count+=1
                    if k=='scales': self.assertEqual(voicing(e,r,close_scale=True)[-1],72+r)
        print(f'Voicings verified: {count}; transpositions: 1872')
    def test_known_examples(self):
        c=load(); self.assertEqual(voicing(c['chords'][0],0),[60,64,67]); self.assertEqual(voicing(c['chords'][0],0,1),[64,67,72]); self.assertIn({'id':'chord-001','root':0,'missing':0},recognize(c,[60,64,67,72])); self.assertEqual(recognize(c,[]),[])
        self.assertGreater(len(recognize(c,[0,4],mode='contains')),0)
        for args in [(c['chords'][0],12),(c['chords'][0],0,3),(c['chords'][0],0,0,61)]:
            with self.assertRaises(ValueError): voicing(*args)
    def test_js_python_equivalence(self):
        c=load(); expected=[]
        for k in ('chords','scales'):
            for e in c[k]:
                for r in range(12):
                    expected.append([e['id'],r,transpose(e,r),[voicing(e,r,i) for i in range(len(e['semitones']))]])
        cases=[[0,4,7],[0,3,7,10],[0,2,4,5,7,9,11],[0,4,8],[0,3,6,9],[60,72],[11,1,6],[],[-1,3,6]]
        expected_matches=[recognize(c,n,k,m) for n in cases for k in ('chords','scales') for m in ('exact','contains')]
        js='''import fs from 'node:fs'; import {transpose,voicing,recognize} from './engine.mjs';const c=JSON.parse(fs.readFileSync('catalog.json','utf8')),v=[],m=[];for(const k of ['chords','scales'])for(const e of c[k])for(let r=0;r<12;r++)v.push([e.id,r,transpose(e,r),e.semitones.map((_,i)=>voicing(e,r,i))]);for(const n of JSON.parse(process.argv[1]))for(const k of ['chords','scales'])for(const mode of ['exact','contains'])m.push(recognize(c,n,k,mode));console.log(JSON.stringify([v,m]));'''
        actual=json.loads(subprocess.check_output(['node','--input-type=module','-e',js,json.dumps(cases)],cwd=HERE,text=True)); self.assertEqual(actual,[expected,expected_matches]); print(f'JS/Python parity: {len(expected)} transpositions and {len(expected_matches)} recognition cases')

if __name__=='__main__': unittest.main(verbosity=2)
