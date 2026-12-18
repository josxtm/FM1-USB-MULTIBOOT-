import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event, event_from_dict, load_json, consensus, evaluate
from adapters import AdapterBlocked, BasicPitchONNX, Dettato, BLOCKED

def e(p=60,t=0,end=1,engine='a',family='a',**kw):
    return Event(p,t,end,engine,model_family=family,model_id=family,model_revision='r1',**kw)

class HybridTests(unittest.TestCase):
    def test_roundtrip_all_ends(self):
        a=e(note_off=.8,audible_end=1.2,role='bass',spectral_evidence={'x':1})
        self.assertEqual(event_from_dict(json.loads(json.dumps(a.export()))),a)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'events.json'; path.write_text(json.dumps([a.export()]))
            self.assertEqual(load_json(path),[a])
        with self.assertRaises(ValueError): event_from_dict({**a.export(),'duration':999})
    def test_same_family_cannot_vote_twice(self):
        r=consensus([e(engine='python',family='bp'),e(engine='wasm',family='bp')])
        self.assertFalse(r['accepted']); self.assertEqual(len(r['original_events']),2)
    def test_identity_required(self):
        self.assertFalse(consensus([Event(60,0,1,'a'),e(engine='b',family='b')])['accepted'])
    def test_timing_abstains_without_evidence(self):
        r=consensus([e(t=.01),e(t=.02,engine='b',family='b')])
        self.assertFalse(r['accepted']); self.assertIn('timing',r['abstained'][0]['reason'])
    def test_evidence_selects_not_first(self):
        a=e(confidence=.6,calibration_id='c')
        b=e(t=.01,engine='b',family='b',confidence=.9,calibration_id='c',spectral_evidence={'timing_supported':True})
        r=consensus([a,b]); self.assertEqual(r['accepted'][0]['event']['engine'],'b')
    def test_reattacks_not_merged(self):
        r=consensus([e(t=0),e(t=.04),e(t=.02,engine='b',family='b')])
        self.assertFalse(r['accepted']); self.assertIn('reattack',r['abstained'][0]['reason'])
        r=consensus([e(t=0),e(t=.1),e(t=0,engine='b',family='b'),e(t=.1,engine='b',family='b')])
        self.assertEqual(len(r['accepted']),2)
    def test_drum_and_melodic_pitch_never_agree(self):
        a=e(36,engine='a',family='a'); b=e(36,engine='b',family='b',role='percussion')
        r=consensus([a,b]); self.assertFalse(r['accepted']); self.assertEqual(len(r['abstained']),2)

    def test_octaves_flagged(self):
        r=consensus([e(),e(72,engine='b',family='b')])
        self.assertEqual(len(r['octave_disagreements']),1); self.assertFalse(r['accepted'])
    def test_mirex_duration_and_ends(self):
        self.assertEqual(evaluate([e(end=2)],[e(end=2.39)],offset_mode='mirex')['tp'],1)
        self.assertEqual(evaluate([e(end=.1)],[e(end=.16)],offset_mode='mirex')['tp'],0)
        self.assertEqual(evaluate([e(note_off=.7,audible_end=1.2)],[e(note_off=.7,audible_end=1.4)],offset_mode='mirex',end_field='note_off')['tp'],1)
        with self.assertRaises(ValueError): evaluate([e()],[e()],offset_mode='mirex',end_field='note_off')
    def test_one_to_one_and_silence(self):
        self.assertEqual(evaluate([e(t=.04),e(t=0)],[e(t=.02),e(t=.08)],onset_tolerance=.045)['tp'],2)
        self.assertEqual(evaluate([e()],[e(),e()])['fp'],1)
        self.assertEqual(evaluate([], [e()])['fp'],1)
        self.assertIsNone(evaluate([],[])['f1'])
    def test_confidence_is_not_raw_score(self):
        with self.assertRaises(ValueError): e(confidence=.9)
        self.assertEqual(e(raw_score=.9).confidence,None)
    def test_blocked_adapters(self):
        with self.assertRaises(AdapterBlocked): BasicPitchONNX('/missing/model.onnx','r')
        for adapter in BLOCKED.values():
            with self.assertRaises(AdapterBlocked): adapter.transcribe('missing.wav')
    def test_dettato_converts_tracks(self):
        class Track:
            name='synth'; is_drum=False; program=80; notes=[(0.,1.,60,80)]
        class Model:
            def transcribe(self,path):
                return type('Result',(),{'tracks':[Track()]})()
        with tempfile.NamedTemporaryFile(suffix='.wav') as wav:
            notes=Dettato(Model(),'r').transcribe(wav.name)
        self.assertEqual((notes[0].pitch,notes[0].role,notes[0].instrument),(60,None,'synth'))

if __name__ == '__main__': unittest.main()
