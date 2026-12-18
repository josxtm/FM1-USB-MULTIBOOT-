import hashlib,json,sys,tempfile,unittest,wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from realization import pcm_sha256,verify_realization
from pipeline import digest

class RealizationTests(unittest.TestCase):
 def test_external_pins_and_pcm_identity(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);project=p/'project';refs=p/'refs';wav=p/'audio.wav';project.write_bytes(b'project');refs.write_bytes(b'refs')
   with wave.open(str(wav),'wb') as w:w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(b'\x00\x01'*16)
   m={'composition_id':'test','revision':'1','project_sha256':digest(project),'reference_sha256':digest(refs),'wav_sha256':digest(wav),'pcm_sha256':pcm_sha256(wav),'format':{'channels':1,'sample_rate':16000,'frames':16,'container':'WAV','subtype':'PCM_16'},'render':{'renderer':'test','dependencies':[],'warnings':[]},'kind':'new_render'}
   def save(name,obj):
    f=p/name;f.write_text(json.dumps(obj));return f,digest(f)
   base,bh=save('base.json',m);current,ch=save('current.json',{**m,'kind':'exact_pcm'})
   result=verify_realization(current,ch,project,refs,wav,baseline_path=base,baseline_sha=bh)
   self.assertEqual(result['verified_pcm_relation'],'exact_pcm')
   with self.assertRaises(ValueError):verify_realization(current,ch,project,refs,wav)
   with self.assertRaises(ValueError):verify_realization(current,'0'*64,project,refs,wav,baseline_path=base,baseline_sha=bh)
   wav.write_bytes(wav.read_bytes()[:-1]+b'\x02')
   with self.assertRaises(ValueError):verify_realization(current,ch,project,refs,wav,baseline_path=base,baseline_sha=bh)
