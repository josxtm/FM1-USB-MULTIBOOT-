import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from dettato.evidence.model import CAND_DT
from dettato.evidence.repair import EvidenceRepairer
from dettato.grouper.core import Grouper
from dettato.pipeline import Track,Transcription
from dettato_observer import observe,_group_links

class FakeCandidates:
 def __init__(self,rows):self.rows=rows
 def candidates(self,b):return [self.rows.copy()]
class FakeGroup:
 _tracks=staticmethod(Grouper._tracks)
 def group(self,rep):
  on=rep['onset'];off=rep['offset'];pitch=rep['pitch'];conf=np.full(len(on),.8)
  tracks=self._tracks(on,off,pitch,conf,[(0,np.arange(len(on)))])
  return tracks,{'retune_ratio':1.0}
class FakeModel:
 def __init__(self,rows,raw):
  self.repairer=object.__new__(EvidenceRepairer);self.repairer.model=FakeCandidates(rows);self.repairer.device='cpu';self.repairer.keep_th=.4;self.repairer.insert_th=.6
  self.grouper=FakeGroup();self.raw=raw
 def transcribe(self,source,rate=None):
  rep,_,_=self.repairer._run(self.raw,np.zeros((4,769),dtype=np.float32));groups,_=self.grouper.group(rep)
  return Transcription('synthetic',2.,[Track(g['instrument'],g['program'],g['notes']) for g in groups])
class DettatoObserverTests(unittest.TestCase):
 def test_transfer_vector_and_noninvasive_restoration(self):
  path=Path(__file__).resolve().parents[2]/'docs'/'DETTATO-REPAIR-CAUSAL-96-VECTORS.json';fixture=json.loads(path.read_text());rows=np.zeros(12,dtype=CAND_DT)
  for i,row in enumerate(fixture['candidate_rows']):rows[i]=tuple(row)
  for i in range(8,12):rows[i]=(0,40,-1.,-.9,.2,1)
  raw={k:np.asarray(v) for k,v in fixture['expected']['input'].items()};model=FakeModel(rows,raw);audio=np.zeros(32000,dtype=np.float32)
  stock=model.transcribe(audio,rate=16000);observed,trace=observe(model,audio,rate=16000)
  self.assertEqual(len(trace['raw']),4);self.assertEqual(len(trace['repair']),4);self.assertEqual(len(trace['grouped']),3)
  self.assertEqual(trace['repair_to_raw_identity'],'reconstructed and verified against stock')
  self.assertEqual([x['raw_id'] for x in trace['repair']],[2,3,None,None]);self.assertTrue(all(x['candidate_id'] for x in trace['repair'][2:]))
  self.assertEqual([x['decision'] for x in trace['tokens']],['discarded','discarded','kept','kept'])
  self.assertEqual([x['discard_reason'] for x in trace['tokens'][:2]],['window_boundary','score_below_threshold'])
  self.assertEqual(trace['windows'][0]['candidates'][0]['score_operational'],-1.)
  self.assertEqual(trace['windows'][0]['candidates'][4]['outcome'],'discarded_dedup')
  self.assertEqual(trace['windows'][0]['candidates'][5]['outcome'],'inserted')
  np.testing.assert_array_equal(stock.tracks[0].notes,observed.tracks[0].notes)
  self.assertNotIn('candidates',vars(model.repairer.model));self.assertNotIn('_run',vars(model.repairer));self.assertNotIn('_tracks',vars(model.grouper))
  notes=np.array([[x['onset_retuned'],x['end_retuned'],x['pitch']] for x in trace['repair']]);order=np.lexsort((notes[:,2],notes[:,0]));ordered=notes[order]
  on=ordered[:,0].astype(np.float32).astype(float);off=np.maximum(ordered[:,1],ordered[:,0]+.02).astype(np.float32).astype(float);pitch=ordered[:,2].astype(int);groups=[(0,np.arange(len(on)))];tracks=Grouper._tracks(on,off,pitch,np.full(len(on),.8),groups)
  links,records=_group_links(notes,{'on':on,'off':off,'pitch':pitch,'groups':groups},1.,[Track(x['instrument'],x['program'],x['notes']) for x in tracks])
  self.assertEqual(len(links),3);self.assertEqual(len(records[0]['deduplicated']),1)
  with self.assertRaises(ValueError):_group_links(notes,{'on':on+.01,'off':off,'pitch':pitch,'groups':groups},1.,[Track(x['instrument'],x['program'],x['notes']) for x in tracks])
