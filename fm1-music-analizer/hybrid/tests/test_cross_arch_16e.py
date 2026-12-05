import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cross_arch_16e import compare
class CrossArchTests(unittest.TestCase):
 def test_classifies_numerical_and_musical_changes_and_rejects_input_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a';b=Path(d)/'b';base={'platform':'x','model_sha256':'m','tracks':{'sample.wav':{'wav_sha256':'w','events':[{'pitch':60,'onset':.1,'end':.2,'raw_score':.7}],'quarantine':[],'model_pcm_sha256':'p'}}}
   def save(obj,path):path.write_text(json.dumps(obj))
   save(base,a);save(base,b);self.assertEqual(compare(a,b)['tracks']['sample.wav']['category'],'A_EXACTA')
   base['tracks']['sample.wav']['events'][0]['raw_score']=.70001;save(base,b);self.assertEqual(compare(a,b)['tracks']['sample.wav']['category'],'B_NUMERICA')
   base['tracks']['sample.wav']['events'][0]['pitch']=61;save(base,b);self.assertEqual(compare(a,b)['tracks']['sample.wav']['category'],'C_EVENTOS_DIFERENTES')
   base['tracks']['sample.wav']['wav_sha256']='other';save(base,b)
   with self.assertRaises(ValueError):compare(a,b)
