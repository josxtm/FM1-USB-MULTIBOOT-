import csv,io,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluate_neon import validate_archive,CSV_COLUMNS
from hybrid import Event,event_from_dict
from midi_export import export_midi

class EvaluatorIntegrityTests(unittest.TestCase):
 def alter(self,z,name,data):
  files={n:z.read(n) for n in z.namelist()};files[name]=data;buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w') as w:
   for n,v in files.items():w.writestr(n,v)
  buf.seek(0);return zipfile.ZipFile(buf)
 def make_archive(self,rows,*,count=None,quarantine=None,model=None,rejected_count=0):
  metadata={'channels':1,'sample_rate':16000,'frames':16000};model=model or '2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'
  report={'engine':'basic-pitch','wav_sha256':'test','wav':metadata,'model_sha256':model,'audio_support_gate':'RAW-END-OUTSIDE-AUDIO-72/v1','events':len(rows) if count is None else count,'rejected_temporal_events':rejected_count}
  buf=io.BytesIO();csvbuf=io.StringIO(newline='');w=csv.DictWriter(csvbuf,fieldnames=CSV_COLUMNS,extrasaction='ignore');w.writeheader();w.writerows(rows)
  try:midi,provenance=export_midi([event_from_dict(r) for r in rows],1.)
  except (ValueError,TypeError):midi,provenance=export_midi([],1.)
  report['midi_exported']=sum(x['midi_status']=='exported' for x in provenance);report['midi_abstained']=sum(x['midi_status']=='abstained' for x in provenance)
  with zipfile.ZipFile(buf,'w') as z:
   z.writestr('report.json',json.dumps(report));z.writestr('events.json',json.dumps(rows));z.writestr('events.csv',csvbuf.getvalue());z.writestr('rejected-events.json',json.dumps(quarantine or []));z.writestr('events.mid',midi);z.writestr('midi-provenance.json',json.dumps(provenance))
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
 def test_csv_roles_engine_instrument_and_midi_tampering(self):
  for field,value in [('role','percussion'),('engine','other'),('instrument','invented')]:
   z,meta=self.make_archive([self.good]);reader=csv.DictReader(io.StringIO(z.read('events.csv').decode()));rows=list(reader);rows[0][field]=value;buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=CSV_COLUMNS);w.writeheader();w.writerows(rows)
   with self.subTest(field=field),self.assertRaisesRegex(ValueError,'CSV and JSON'):validate_archive(self.alter(z,'events.csv',buf.getvalue()),'test',meta)
  z,meta=self.make_archive([self.good]);empty,_=export_midi([],1.)
  for bad in (empty,z.read('events.mid')[:20],b''):
   with self.subTest(size=len(bad)),self.assertRaises(ValueError):validate_archive(self.alter(z,'events.mid',bad),'test',meta)
  with self.assertRaisesRegex(ValueError,'MIDI report count mismatch'):validate_archive(self.alter(z,'midi-provenance.json','[]'),'test',meta)
 def test_duplicate_identity_is_rejected(self):
  z,meta=self.make_archive([self.good,self.good])
  with self.assertRaisesRegex(ValueError,'duplicate event identity'):validate_archive(z,'test',meta)
 def test_legitimate_midi_abstention_is_accepted(self):
  other={**self.good,'onset':.15,'end':.25,'duration':.1}
  z,meta=self.make_archive([self.good,other]);self.assertEqual(len(validate_archive(z,'test',meta)[1]),2)
