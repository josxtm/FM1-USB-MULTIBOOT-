import copy,hashlib,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event
from proposal_review import prepare_review,witness_context
class ProposalReviewTests(unittest.TestCase):
 def setUp(self):
  self.event=Event(60,.1,.9,'test').export();self.baseline=[{'id':'group:0','event':self.event}];self.kw={'wav_sha256':'a'*64,'trace_sha256':'b'*64,'baseline_revision':'toy-1','realization_id':'test-realization','frames':16000,'sample_rate':16000};self.evidence={'wav_sha256':'a'*64,'trace_sha256':'b'*64,'method':'independent acoustic evidence'}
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
  for op in bundle['operations']:op['lineage']={'RAW':op['target'],'REPAIR':op['target'],'GROUPED':op['target']}
  bundle['evidence']=copy.deepcopy(self.evidence)
  bh=hashlib.sha256(json.dumps(baseline,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
  _,binding=witness_context(bundle,baseline_sha256=bh,**{k:self.kw[k] for k in ('wav_sha256','trace_sha256','baseline_revision','realization_id','frames','sample_rate')})
  bundle['evidence']['binding_sha256']=binding
  result=prepare_review(baseline,[bundle],witness_verifier=lambda context,digest: digest==binding,**self.kw)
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
 def test_binding_cannot_be_reused_for_another_operation(self):
  old=self.event;new={**old,'end':.8,'duration':.7000000000000001}
  op={'operation':'replace','target':'group:0','previous':old,'candidate':new,'lineage':{'RAW':'r0','REPAIR':'q0','GROUPED':'g0'}}
  p={'id':'batch','action':'atomic_related_edits','targets':['group:0'],'source_stage':'RAW','expected_revision':'toy-1','evidence':copy.deepcopy(self.evidence),'candidate_events':[new],'operations':[op]}
  bh=hashlib.sha256(json.dumps(self.baseline,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
  _,bound=witness_context(p,baseline_sha256=bh,**{k:self.kw[k] for k in ('wav_sha256','trace_sha256','baseline_revision','realization_id','frames','sample_rate')});p['evidence']['binding_sha256']=bound
  verify=lambda context,digest: digest==bound
  self.assertEqual(prepare_review(self.baseline,[p],witness_verifier=verify,**self.kw)['proposals'][0]['status'],'diagnostic_proposed')
  variants=[]
  for field,value in [('end',.75),('pitch',61),('onset',.2)]:
   q=copy.deepcopy(p);q['candidate_events'][0][field]=value
   if field in ('end','onset'):q['candidate_events'][0]['duration']=q['candidate_events'][0]['end']-q['candidate_events'][0]['onset']
   q['operations'][0]['candidate']=copy.deepcopy(q['candidate_events'][0]);variants.append(q)
  q=copy.deepcopy(p);q['operations'][0]['lineage']['RAW']='other';variants.append(q)
  q=copy.deepcopy(p);q['operations'][0]['operation']='remove';q['operations'][0].pop('candidate');q['candidate_events']=[];variants.append(q)
  q=copy.deepcopy(p);q['evidence'].pop('binding_sha256');variants.append(q)
  for q in variants:
   with self.subTest(q=q):self.assertNotEqual(prepare_review(self.baseline,[q],witness_verifier=verify,**self.kw)['proposals'][0]['status'],'diagnostic_proposed')
  self.assertNotEqual(prepare_review(self.baseline,[p],witness_verifier=verify,**{**self.kw,'realization_id':'other'})['proposals'][0]['status'],'diagnostic_proposed')
  with self.assertRaises(ValueError):prepare_review(self.baseline,[{**p,'expected_revision':'stale'}],witness_verifier=verify,**self.kw)
 def test_binding_for_one_event_cannot_authorize_another(self):
  other=Event(62,.1,.9,'test').export();baseline=[{'id':'one','event':self.event},{'id':'two','event':other}]
  def proposal(target,before):
   after={**before,'end':.8,'duration':.7000000000000001};return {'id':'bundle','action':'atomic_related_edits','targets':[target],'source_stage':'RAW','expected_revision':'toy-1','evidence':copy.deepcopy(self.evidence),'candidate_events':[after],'operations':[{'operation':'replace','target':target,'previous':before,'candidate':after,'lineage':{'RAW':target,'REPAIR':target,'GROUPED':target}}]}
  a=proposal('one',self.event);bh=hashlib.sha256(json.dumps(baseline,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
  _,digest=witness_context(a,baseline_sha256=bh,**{k:self.kw[k] for k in ('wav_sha256','trace_sha256','baseline_revision','realization_id','frames','sample_rate')});a['evidence']['binding_sha256']=digest
  b=proposal('two',other);b['evidence']['binding_sha256']=digest
  verifier=lambda context,h:h==digest
  self.assertEqual(prepare_review(baseline,[a],witness_verifier=verifier,**self.kw)['proposals'][0]['status'],'diagnostic_proposed')
  self.assertNotEqual(prepare_review(baseline,[b],witness_verifier=verifier,**self.kw)['proposals'][0]['status'],'diagnostic_proposed')
