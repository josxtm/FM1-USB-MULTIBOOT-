import json,sys,tempfile,unittest,wave,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline import filter_audio_support,digest
from run_dettato_observer import compare_stock,json_safe

class ObserverContractTests(unittest.TestCase):
 def make_archive(self,path,notes,*,tamper=False,frame_delta=0):
  raw=[dict(pitch=int(v[2]),onset=float(v[0]),end=float(v[1]),engine='dettato',velocity=int(v[3]),velocity_source='engine_estimated',gm_program=80,program_source='engine_predicted',instrument='Lead',role=None,track_id='0',model_family='dettato',model_id='dettato-pipeline',model_revision='model') for v in notes]
  good,bad=filter_audio_support(raw,16000,16000)
  if tamper and bad:bad[0]['event_index']=0
  report={'engine':'dettato','wav_sha256':self.wav_sha,'model_sha256':'model','wav':{'frames':16000+frame_delta,'sample_rate':16000,'channels':1},'events':len(good),'rejected_temporal_events':len(bad)}
  with zipfile.ZipFile(path,'w') as z:z.writestr('report.json',json.dumps(report));z.writestr('events.json',json.dumps([e.export() for e in good]));z.writestr('rejected-events.json',json.dumps(bad))
 def test_stock_comparison_checks_full_precision_and_provenance(self):
  tracks=[{'is_drum':False,'program':80,'name':'Lead','notes':[[.1,.2,60.,75.]]}]
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'stock.zip';self.make_wav(Path(d));self.make_archive(p,tracks[0]['notes'])
   self.assertTrue(compare_stock(tracks,p,self.wav_sha,'model',wav_path=self.wav)['exact_equal'])
   tracks[0]['notes'][0][1]+=.000000001
   self.assertFalse(compare_stock(tracks,p,self.wav_sha,'model',wav_path=self.wav)['exact_equal'])
   with self.assertRaises(ValueError):compare_stock(tracks,p,'other','model',wav_path=self.wav)
 def make_wav(self,d):
  self.wav=d/'source.wav'
  with wave.open(str(self.wav),'wb') as w:w.setparams((1,2,16000,16000,'NONE','not compressed'));w.writeframes(bytes(32000))
  self.wav_sha=digest(self.wav)
 def test_raw_partition_and_quarantines_exactly_match(self):
  good=[[.1,.2,60.,75.] for _ in range(123)];bad=[[-.01,.2,61.,75.],[.9,1.1,62.,75.],[.4,.4,63.,75.],[.2,float('nan'),64.,75.]];tracks=[{'is_drum':False,'program':80,'name':'Lead','notes':good+bad}]
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'stock.zip';self.make_wav(Path(d));single=[{'is_drum':False,'program':80,'name':'Lead','notes':good+[bad[1]]}];self.make_archive(p,single[0]['notes']);r=compare_stock(single,p,self.wav_sha,'model',wav_path=self.wav)
   self.assertEqual((r['status'],r['raw_count'],r['valid_count'],r['quarantine_count']),('PASS',124,123,1))
   self.make_archive(p,tracks[0]['notes']);r=compare_stock(tracks,p,self.wav_sha,'model',wav_path=self.wav)
   self.assertEqual((r['status'],r['raw_count'],r['valid_count'],r['quarantine_count']),('PASS',127,123,4))
   self.make_archive(p,tracks[0]['notes'],tamper=True);self.assertEqual(compare_stock(tracks,p,self.wav_sha,'model',wav_path=self.wav)['status'],'FAIL')
   self.make_archive(p,tracks[0]['notes'],frame_delta=1)
   with self.assertRaisesRegex(ValueError,'declared WAV metadata'):compare_stock(tracks,p,self.wav_sha,'model',wav_path=self.wav)
   self.assertEqual(json_safe({'x':float('nan')}),{'x':'nan'})
