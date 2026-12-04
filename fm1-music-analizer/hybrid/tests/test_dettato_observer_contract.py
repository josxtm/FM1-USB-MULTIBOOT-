import io,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run_dettato_observer import compare_stock
class ObserverContractTests(unittest.TestCase):
 def test_stock_comparison_checks_full_precision_and_provenance(self):
  tracks=[{'is_drum':False,'program':80,'name':'Lead','notes':[[.1,.2,60.,75.]]}]
  event={'onset':.1,'end':.2,'pitch':60,'velocity':75,'role':None,'gm_program':80,'instrument':'Lead'}
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'stock.zip'
   with zipfile.ZipFile(p,'w') as z:
    z.writestr('report.json',json.dumps({'engine':'dettato','wav_sha256':'wav','model_sha256':'model'}));z.writestr('events.json',json.dumps([event]))
   self.assertTrue(compare_stock(tracks,p,'wav','model')['exact_equal'])
   tracks[0]['notes'][0][1]+=.000000001
   self.assertFalse(compare_stock(tracks,p,'wav','model')['exact_equal'])
   with self.assertRaises(ValueError):compare_stock(tracks,p,'other','model')
