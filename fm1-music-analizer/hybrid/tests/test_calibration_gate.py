import hashlib,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event
from calibration_gate import check_provenance
class CalibrationGateTests(unittest.TestCase):
 def test_valid_integrity_is_not_approval(self):
  with tempfile.TemporaryDirectory() as d:
   wav=Path(d)/'in.wav';wav.write_bytes(b'fake-wave-for-hash'); wav_sha=hashlib.sha256(wav.read_bytes()).hexdigest(); p=Path(d)/'manifest.json';doc={'method':'synthetic test','calibration_bank_sha256':'b'*64,'review_reference':'local test','data_split':'calibration','families':{'family':{'model':'r1'}}};p.write_text(json.dumps(doc));sha=hashlib.sha256(p.read_bytes()).hexdigest()
   e=Event(60,0,1,'test',model_family='family',model_id='model',model_revision='r1',spectral_evidence={'wav_sha256':wav_sha})
   self.assertFalse(check_provenance(p,sha,wav,[e])['selection_allowed'])
   wav.write_bytes(b'other');
   with self.assertRaises(ValueError):check_provenance(p,sha,wav,[e])
   wav.write_bytes(b'fake-wave-for-hash')
   with self.assertRaises(ValueError):check_provenance(p,'0'*64,wav,[e])
   e2=Event(60,0,1,'test',model_family='family',model_id='model',model_revision='r2')
   with self.assertRaises(ValueError):check_provenance(p,sha,wav,[e2])
