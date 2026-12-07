import json, os, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event, evaluate, event_from_dict
from acceptance import check_regression
try:
    import jsonschema
    import mir_eval
    import numpy as np
except ImportError:
    if os.environ.get('FM1_REQUIRE_QA_DEPS') == '1':
        raise
    jsonschema=mir_eval=np=None

class GateTests(unittest.TestCase):
    def test_no_aggregate_masking(self):
        b={'a':{'tp':2,'fp':0,'fn':1},'b':{'tp':1,'fp':1,'fn':2}}
        c={'a':{'tp':1,'fp':0,'fn':2},'b':{'tp':3,'fp':0,'fn':0}}
        self.assertFalse(check_regression(b,c)['pass'])
        self.assertFalse(check_regression(b,{'a':c['a']})['pass'])
        self.assertTrue(check_regression(b,b)['pass'])

@unittest.skipIf(mir_eval is None, 'mir_eval/jsonschema optional locally; required in CI')
class ExternalTests(unittest.TestCase):
    def test_schema_roundtrip(self):
        schema=json.loads((Path(__file__).resolve().parents[1]/'event.schema.json').read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
        row=Event(60,0,1,'test',note_off=.8,audible_end=1.2).export()
        jsonschema.validate(row,schema)
        self.assertEqual(event_from_dict(row).export(),row)
        row['pitch']=200
        with self.assertRaises(jsonschema.ValidationError): jsonschema.validate(row,schema)
    def test_mir_eval_boundaries(self):
        for onset, end in [(1.05,1.15), (1.0501,1.15), (1.0,1.15), (1.0,1.1501)]:
            ref=[Event(60,1.0,1.1,'ref')]
            pred=[Event(60,onset,end,'pred')]
            a=np.array([[1.0,1.1]]); b=np.array([[onset,end]])
            hz=mir_eval.util.midi_to_hz(np.array([60]))
            expected=len(mir_eval.transcription.match_notes(a,hz,b,hz))
            self.assertEqual(evaluate(ref,pred,offset_mode='mirex')['tp'],expected)

    def test_mir_eval_independent_matching(self):
        ref=[Event(60,0,2,'ref'),Event(62,3,3.2,'ref')]
        pred=[Event(60,.02,2.35,'test'),Event(62,3.02,3.24,'test'),Event(62,3.02,3.24,'test')]
        result=evaluate(ref,pred,offset_mode='mirex')
        intervals=lambda xs: np.array([[x.onset,x.end] for x in xs])
        pitches=lambda xs: mir_eval.util.midi_to_hz(np.array([x.pitch for x in xs]))
        matches=mir_eval.transcription.match_notes(intervals(ref),pitches(ref),intervals(pred),pitches(pred),onset_tolerance=.05,offset_ratio=.2,offset_min_tolerance=.05)
        self.assertEqual((result['tp'],result['fp'],result['fn']),(len(matches),len(pred)-len(matches),len(ref)-len(matches)))

class IdentityTests(unittest.TestCase):
    def test_aggregate_gain_cannot_hide_lost_reference(self):
        from acceptance import check_note_identities
        self.assertFalse(check_note_identities({'a':['note1','note2']},{'a':['note2','note3','note4']})['pass'])
        self.assertTrue(check_note_identities({'a':['note1']},{'a':['note1','note2']})['pass'])
        self.assertFalse(check_note_identities({'a':['note1']},{})['pass'])

@unittest.skipIf(mir_eval is None, 'mir_eval required')
class BlockDiagnosticsTests(unittest.TestCase):
    def test_comparison_keeps_both_unmatched_sides(self):
        from diagnose_blocks import compare
        a=[{'pitch':60,'onset':0.,'end':1.},{'pitch':62,'onset':2.,'end':3.}]
        b=[{'pitch':60,'onset':0.,'end':1.},{'pitch':64,'onset':2.1,'end':3.}]
        r=compare(a,b,[2.])['onset']
        self.assertEqual(r['matches'],1); self.assertEqual(r['full_only'][0]['pitch'],62); self.assertEqual(r['block_only'][0]['pitch'],64)
