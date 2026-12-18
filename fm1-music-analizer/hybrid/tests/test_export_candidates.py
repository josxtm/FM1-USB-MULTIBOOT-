import json,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from export_candidates import export
class CandidateExportTests(unittest.TestCase):
 def test_no_truth_labels_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);wav=root/'in.wav';wav.write_bytes(b'audio');archive=root/'result.zip'
   names=('events.json','events.csv','events.mid','midi-provenance.json','rejected-events.json','consensus.json','report.json')
   with zipfile.ZipFile(archive,'w') as z:
    for name in names:z.writestr(name,'[]' if name=='rejected-events.json' else '{}')
   row={'pitch':60,'onset':.1,'end':.2,'duration':.1,'raw_score':.7}
   with patch('export_candidates.check_wav',return_value={'sample_rate':16000}),patch('export_candidates.validate_archive',return_value=({'engine':'basic-pitch','model_sha256':'m'},[row],0)):
    output=root/'out.json';result=export(wav,archive,output);candidate=result['candidates'][0]
    self.assertEqual(candidate['raw_score'],.7);self.assertIsNone(candidate['confidence']);self.assertIsNone(candidate['reference_scope']);self.assertNotIn('label',candidate)
    before=output.read_bytes()
    with self.assertRaises(FileExistsError):export(wav,archive,output)
    self.assertEqual(output.read_bytes(),before)
