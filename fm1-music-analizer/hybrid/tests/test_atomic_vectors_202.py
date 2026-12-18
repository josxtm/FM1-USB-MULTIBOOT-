"""Translate Dot's frame vectors into the diagnostic reviewer contract.

Fixture witness labels are test inputs, not evidence that real removals are safe.
"""
import copy,hashlib,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event
from proposal_review import prepare_review,witness_context

FIXTURE=Path(__file__).resolve().parents[2]/'docs'/'ATOMIC-RELATED-EDITS-QA-202.json'
def event(row):
 return Event(row[2],row[3]/1000,row[4]/1000,'fixture',track_id=str(row[1])).export()

def translate(proposal):
 operations=[];candidates=[];targets=[]
 for kind,target,before,after in proposal['operations']:
  op={'operation':kind,'target':target,'previous':event(before) if before else None,'lineage':{'RAW':target,'REPAIR':target,'GROUPED':target}}
  if after:
   op['candidate']=event(after);candidates.append(op['candidate'])
  operations.append(op);targets.append(target)
 return {'id':proposal['id'],'action':'atomic_related_edits','targets':targets,'source_stage':'RAW','expected_revision':proposal['expected_revision'],'evidence':{'wav_sha256':'a'*64,'trace_sha256':'b'*64,'method':'synthetic fixture only','fixture_witness':proposal['witness']},'candidate_events':candidates,'operations':operations}

class AtomicScientificVectors(unittest.TestCase):
 def test_eleven_vectors_and_stock_immutability(self):
  fixture=json.loads(FIXTURE.read_text());self.assertEqual(len(fixture['vectors']),11)
  baseline=[{'id':row[0],'event':event(row)} for row in fixture['stock']]
  kwargs={'wav_sha256':'a'*64,'trace_sha256':'b'*64,'frames':fixture['support_frames'],'sample_rate':1000,'baseline_revision':fixture['source_revision'],'realization_id':'synthetic-fixture','witness_verifier':lambda c,h:c['acoustic_evidence'].get('fixture_witness')=='verified_fixture'}
  for vector in fixture['vectors']:
   with self.subTest(vector=vector['id']):
    frozen=copy.deepcopy(baseline);eligible=[]
    for raw in vector['proposals']:
     # Callback is a test-only oracle; it must not be used as evidence in production.
     p=translate(raw)
     bh=hashlib.sha256(json.dumps(baseline,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
     _,binding=witness_context(p,wav_sha256=kwargs['wav_sha256'],trace_sha256=kwargs['trace_sha256'],baseline_revision=kwargs['baseline_revision'],baseline_sha256=bh,realization_id=kwargs['realization_id'],frames=kwargs['frames'],sample_rate=kwargs['sample_rate'])
     p['evidence']['binding_sha256']=binding
     try:prepare_review(baseline,[p],**kwargs)
     except ValueError:continue
     eligible.append(p)
    review=prepare_review(baseline,eligible,**kwargs)
    self.assertEqual(baseline,frozen)
    accepted=[p for p in review['proposals'] if p['status']=='diagnostic_proposed']
    self.assertEqual([p['id'] for p in accepted],vector['preview_clusters'])
    preview={row[0]:row[:] for row in fixture['stock']}
    by_id={p['id']:p for p in vector['proposals']}
    for p in accepted:
     for kind,target,before,after in by_id[p['id']]['operations']:
      if kind=='remove':del preview[target]
      else:preview[target]=after
    self.assertEqual(sorted(preview.values()),sorted(vector['preview_notes']))
    self.assertTrue(all(not p['automatic_application'] for p in review['proposals']))
