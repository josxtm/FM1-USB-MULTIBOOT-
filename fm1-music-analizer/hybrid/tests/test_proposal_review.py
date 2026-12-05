import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event
from proposal_review import prepare_review
class ProposalReviewTests(unittest.TestCase):
 def setUp(self):
  self.event=Event(60,.1,.9,'test').export();self.baseline=[{'id':'group:0','event':self.event}];self.kw={'wav_sha256':'a'*64,'trace_sha256':'b'*64,'baseline_revision':'toy-1','frames':16000,'sample_rate':16000};self.evidence={'wav_sha256':'a'*64,'trace_sha256':'b'*64,'method':'independent acoustic evidence'}
 def test_no_mutation_and_conflict_abstention(self):
  candidate={**self.event,'end':.8,'duration':.7};p={'id':'p1','action':'restore_end','targets':['group:0'],'source_stage':'RAW','evidence':self.evidence,'candidate_events':[candidate]};original=copy.deepcopy(self.baseline)
  result=prepare_review(self.baseline,[p,{**p,'id':'p2'}],**self.kw)
  self.assertEqual(self.baseline,original);self.assertEqual(result['baseline'],original);self.assertEqual([x['status'] for x in result['proposals']],['abstained_conflict']*2);self.assertFalse(result['proposals'][0]['automatic_application'])
 def test_invalid_provenance_fields_and_missing_identity(self):
  p={'id':'p1','action':'restore_end','targets':['group:0'],'source_stage':'RAW','evidence':self.evidence,'candidate_events':[{**self.event,'onset':.2,'duration':.7}]}
  with self.assertRaises(ValueError):prepare_review(self.baseline,[p],**self.kw)
  with self.assertRaises(ValueError):prepare_review(self.baseline,[{**p,'evidence':{}}],**self.kw)
  split={**p,'action':'reject_merge','candidate_events':[{**self.event,'onset':.2,'duration':.7},{**self.event,'onset':.3,'duration':.6}]}
  with self.assertRaises(ValueError):prepare_review(self.baseline,[split],**self.kw)
 def test_atomic_related_edits_and_overlap(self):
  parent={**self.event,'onset':.1,'end':.245,'duration':.145,'track_id':'0'}
  child={**self.event,'onset':.26,'end':.44,'duration':.18,'track_id':'0'}
  baseline=[{'id':'parent','event':parent},{'id':'child','event':child}]
  restored={**parent,'end':.41,'duration':.31}
  single={'id':'one','action':'restore_end','targets':['parent'],'source_stage':'RAW','evidence':self.evidence,'candidate_events':[restored]}
  self.assertEqual(prepare_review(baseline,[single],**self.kw)['proposals'][0]['abstention_reason'],'overlap_or_existing_identity')
  bundle={**single,'id':'bundle','action':'atomic_related_edits','targets':['parent','child'],'expected_revision':'toy-1','operations':[{'operation':'replace','target':'parent','previous':parent,'candidate':restored},{'operation':'remove','target':'child','previous':child}]}
  result=prepare_review(baseline,[bundle],witness_verifier=lambda evidence: True,**self.kw)
  self.assertEqual(result['proposals'][0]['status'],'diagnostic_proposed')
  self.assertFalse(result['proposals'][0]['automatic_application']);self.assertEqual(result['baseline'],baseline)
  self.assertEqual(prepare_review(baseline,[bundle],**self.kw)['proposals'][0]['abstention_reason'],'independent_witness_unverified')
 def test_redundant_duplicate_and_existing_recovery_abstain(self):
  redundant={'id':'r','action':'restore_end','targets':['group:0'],'source_stage':'RAW','evidence':self.evidence,'candidate_events':[self.event]}
  self.assertEqual(prepare_review(self.baseline,[redundant],**self.kw)['proposals'][0]['abstention_reason'],'redundant_restoration')
  recovery={**redundant,'action':'recover_identity','targets':[]}
  result=prepare_review(self.baseline,[recovery,{**recovery,'id':'r2'}],**self.kw)
  self.assertTrue(all(x['status']=='abstained_conflict' for x in result['proposals']))
 def test_atomic_rejects_stale_previous_and_invalid_restore_subtype(self):
  changed={**self.event,'pitch':61};op={'operation':'replace','target':'group:0','previous':self.event,'candidate':changed,'subtype':'restore_end'}
  p={'id':'p','action':'atomic_related_edits','targets':['group:0'],'source_stage':'RAW','expected_revision':'toy-1','evidence':self.evidence,'candidate_events':[changed],'operations':[op]}
  with self.assertRaises(ValueError):prepare_review(self.baseline,[p],**self.kw)
  op={**op,'subtype':'generic','previous':{**self.event,'pitch':62}}
  with self.assertRaises(ValueError):prepare_review(self.baseline,[{**p,'operations':[op]}],**self.kw)
  with self.assertRaises(ValueError):prepare_review(self.baseline,[{**p,'expected_revision':'old'}],**self.kw)
