import csv, io, json, math, sys, tempfile, unittest, wave, zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline import filter_audio_support,run

class AudioSupportTests(unittest.TestCase):
 def test_overlap_preserves_original_json_csv_and_other_midi(self):
  import hashlib,pretty_midi
  class Stub:
   def __init__(self,*args):pass
   def transcribe_raw(self,wav):return [{'pitch':68,'onset':.2,'end':.5,'engine':'stub'},{'pitch':68,'onset':.4,'end':.7,'engine':'stub'},{'pitch':60,'onset':.1,'end':.3,'engine':'stub'}]
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);wav=d/'a.wav';model=d/'m.onnx';out=d/'out.zip';model.write_bytes(b'model')
   with wave.open(str(wav),'wb') as w:w.setparams((1,2,16000,16000,'NONE','not compressed'));w.writeframes(bytes(32000))
   with patch('pipeline.BasicPitchONNX',Stub):run(wav,model,hashlib.sha256(b'model').hexdigest(),out)
   with zipfile.ZipFile(out) as z:
    self.assertEqual(len(json.loads(z.read('events.json'))),3);self.assertEqual(len(list(csv.DictReader(io.StringIO(z.read('events.csv').decode())))),3)
    self.assertEqual([x['midi_status'] for x in json.loads(z.read('midi-provenance.json'))],['abstained','abstained','exported'])
    self.assertEqual([n.pitch for t in pretty_midi.PrettyMIDI(io.BytesIO(z.read('events.mid'))).instruments for n in t.notes],[60])
 def test_input_changed_during_inference_refuses_output(self):
  import hashlib
  class Stub:
   def __init__(self,*args):pass
   def transcribe_raw(self,wav):
    with open(wav,'ab') as f:f.write(b'changed')
    return []
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);wav=d/'a.wav';model=d/'m.onnx';out=d/'out.zip';model.write_bytes(b'model')
   with wave.open(str(wav),'wb') as w:w.setparams((1,2,16000,100,'NONE','not compressed'));w.writeframes(bytes(200))
   with patch('pipeline.BasicPitchONNX',Stub),self.assertRaisesRegex(ValueError,'changed during inference'):run(wav,model,hashlib.sha256(b'model').hexdigest(),out)
   self.assertFalse(out.exists())
 def test_short_final_sample_kept_in_json_csv_but_abstained_in_midi(self):
  import hashlib,pretty_midi
  class Stub:
   def __init__(self,*args):pass
   def transcribe_raw(self,wav):return [{'pitch':60,'onset':.1,'end':.2,'engine':'stub'},{'pitch':61,'onset':16019/16000,'end':16020/16000,'engine':'stub'}]
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);wav=d/'a.wav';model=d/'m.onnx';out=d/'out.zip';model.write_bytes(b'model')
   with wave.open(str(wav),'wb') as w:w.setparams((1,2,16000,16020,'NONE','not compressed'));w.writeframes(bytes(32040))
   with patch('pipeline.BasicPitchONNX',Stub):run(wav,model,hashlib.sha256(b'model').hexdigest(),out)
   with zipfile.ZipFile(out) as z:
    self.assertEqual(len(json.loads(z.read('events.json'))),2);self.assertEqual(len(list(csv.DictReader(io.StringIO(z.read('events.csv').decode())))),2)
    self.assertEqual(json.loads(z.read('midi-provenance.json'))[1]['midi_status'],'abstained')
    self.assertEqual(sum(len(x.notes) for x in pretty_midi.PrettyMIDI(io.BytesIO(z.read('events.mid'))).instruments),1)
 def test_exact_boundary_and_invalid_values(self):
  base={'pitch':60,'onset':.5265,'engine':'stub'}
  rows=[{**base,'end':v} for v in (5.49,5.5,5.7392,6.005,math.nan,math.inf,.5265,.1)]
  rows += [{**base,'onset':-.01,'end':1.}, {**base,'onset':5.5,'end':5.6}]
  good,bad=filter_audio_support(rows,88000,16000)
  self.assertEqual([x.end for x in good],[5.49,5.5]);self.assertEqual(len(bad),8)
  self.assertEqual(bad[0]['raw_end'],5.7392);self.assertEqual(bad[2]['raw_end'],'nan')
  self.assertIsNone(good[1].note_off);self.assertIsNone(good[1].audible_end)
  self.assertFalse(filter_audio_support([{**base,'end':5.49,'note_off':5.50000001}],88000,16000)[0])
 def test_wav_to_json_csv_midi(self):
  import pretty_midi
  class Stub:
   def __init__(self,*args):pass
   def transcribe_raw(self,wav):
    return [{'pitch':60+i,'onset':.5265,'end':v,'engine':'stub'} for i,v in enumerate((5.49,5.5,5.7392,6.005))]
  with tempfile.TemporaryDirectory() as d:
   d=Path(d); wav=d/'a.wav';model=d/'m.onnx';out=d/'out.zip';model.write_bytes(b'model')
   with wave.open(str(wav),'wb') as w:w.setparams((1,2,16000,88000,'NONE','not compressed'));w.writeframes(bytes(176000))
   import hashlib
   with patch('pipeline.BasicPitchONNX',Stub):report=run(wav,model,hashlib.sha256(b'model').hexdigest(),out)
   self.assertEqual((report['events'],report['rejected_temporal_events']),(2,2))
   with zipfile.ZipFile(out) as z:
    rows=json.loads(z.read('events.json'));rejected=json.loads(z.read('rejected-events.json'))
    self.assertEqual([x['end'] for x in rows],[5.49,5.5]);self.assertEqual([x['raw_end'] for x in rejected],[5.7392,6.005])
    self.assertEqual(len(list(csv.DictReader(io.StringIO(z.read('events.csv').decode())))),2)
    midi=pretty_midi.PrettyMIDI(io.BytesIO(z.read('events.mid')))
    self.assertEqual(sum(len(x.notes) for x in midi.instruments),2)
    self.assertTrue(all(n.end<=5.5 for t in midi.instruments for n in t.notes))
