import csv,io,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluate_neon import validate_archive
from hybrid import Event

class EvaluatorIntegrityTests(unittest.TestCase):
 def make_archive(self,rows,*,count=None,quarantine=None,model=None,rejected_count=0):
  metadata={'channels':1,'sample_rate':16000,'frames':16000};model=model or '2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'
  report={'engine':'basic-pitch','wav_sha256':'test','wav':metadata,'model_sha256':model,'audio_support_gate':'RAW-END-OUTSIDE-AUDIO-72/v1','events':len(rows) if count is None else count,'rejected_temporal_events':rejected_count}
  buf=io.BytesIO();csvbuf=io.StringIO(newline='');w=csv.DictWriter(csvbuf,fieldnames=['pitch','onset','end']);w.writeheader();w.writerows([{k:r[k] for k in ('pitch','onset','end')} for r in rows])
  with zipfile.ZipFile(buf,'w') as z:
   z.writestr('report.json',json.dumps(report));z.writestr('events.json',json.dumps(rows));z.writestr('events.csv',csvbuf.getvalue());z.writestr('rejected-events.json',json.dumps(quarantine or []))
  buf.seek(0);return zipfile.ZipFile(buf),metadata
 def setUp(self):
  self.model='2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'
  self.good=Event(60,.1,.2,'basic-pitch-python',model_family='basic-pitch',model_id='basic-pitch',model_revision=self.model).export()
 def test_valid_and_wrong_count_or_model(self):
  z,meta=self.make_archive([self.good]);self.assertEqual(len(validate_archive(z,'test',meta)[1]),1)
  for kwargs in ({'count':0},{'model':'0'*64},{'quarantine':[{'raw':{},'reason':'test','status':'abstained_out_of_support_or_invalid'}]}):
   z,meta=self.make_archive([self.good],**kwargs)
   with self.assertRaises(ValueError):validate_archive(z,'test',meta)
 def test_outside_support_rejected_before_role_filter(self):
  for role in (None,'percussion'):
   bad={**self.good,'end':1.01,'duration':.91,'role':role};z,meta=self.make_archive([bad])
   with self.subTest(role=role),self.assertRaisesRegex(ValueError,'outside physical audio'):validate_archive(z,'test',meta)
 def test_nonfinite_and_schema(self):
  for bad in ({**self.good,'end':float('nan')},{**self.good,'pitch':128}):
   z,meta=self.make_archive([bad])
   with self.assertRaises(ValueError):validate_archive(z,'test',meta)
 def test_quarantine_must_really_be_invalid(self):
  q={'event_index':1,'raw':self.good,'raw_end':self.good['end'],'reason':'claimed invalid','status':'abstained_out_of_support_or_invalid'}
  z,meta=self.make_archive([self.good],quarantine=[q],rejected_count=1)
  with self.assertRaisesRegex(ValueError,'falsely marked'):validate_archive(z,'test',meta)
  bad={**self.good,'end':1.2,'duration':1.1};q.update(raw=bad,raw_end=1.2)
  z,meta=self.make_archive([self.good],quarantine=[q],rejected_count=1)
  self.assertEqual(validate_archive(z,'test',meta)[2],1)
