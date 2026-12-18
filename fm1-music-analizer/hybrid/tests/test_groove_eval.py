import hashlib,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
try:
 import mir_eval,pretty_midi
except ImportError: mir_eval=pretty_midi=None
@unittest.skipIf(mir_eval is None,'evaluation dependencies absent')
class GrooveEvaluationTests(unittest.TestCase):
 def test_counts_and_unsupported_baseline(self):
  from evaluate_groove import evaluate
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); midi=root/'test.mid'; pm=pretty_midi.PrettyMIDI();track=pretty_midi.Instrument(0,is_drum=True)
   track.notes.append(pretty_midi.Note(100,36,.2,.3)); pm.instruments.append(track);pm.write(str(midi))
   manifest=root/'manifest.json';manifest.write_text(json.dumps({'member_midi_sha256':hashlib.sha256(midi.read_bytes()).hexdigest(),'crop':{'sha256':'a'*64},'evaluation':{'boundary_start_s':.05,'boundary_end_s':7.95,'onset_tolerance_s':.05}}))
   def archive(engine):
    p=root/(engine+'.zip'); notes=[{'role':'percussion','onset':.21,'pitch':36}]
    with zipfile.ZipFile(p,'w') as z:z.writestr('report.json',json.dumps({'engine':engine,'wav_sha256':'a'*64}));z.writestr('events.json',json.dumps(notes))
    return p
   scored=evaluate(midi,archive('dettato'),manifest);self.assertEqual((scored['tp'],scored['fp'],scored['fn']),(1,0,0))
   self.assertEqual(evaluate(midi,archive('basic-pitch'),manifest)['status'],'SKIPPED')
   midi.write_bytes(b'changed')
   with self.assertRaises(ValueError):evaluate(midi,root/'dettato.zip',manifest)
