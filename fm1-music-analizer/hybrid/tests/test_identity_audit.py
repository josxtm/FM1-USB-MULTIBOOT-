import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from identity_audit import compare_identities
class IdentityAuditTests(unittest.TestCase):
 def test_equal_counts_cannot_hide_reassignment_and_changes(self):
  old={'a':{'pitch':60,'onset':0.,'end':1.},'false':{'pitch':64,'onset':0.,'end':1.}}
  new={'a':{'pitch':60,'onset':0.,'end':.8},'b':{'pitch':62,'onset':1.,'end':2.}}
  r=compare_identities(['ref1','ref2'],old,new,[['ref1','a']],[['ref2','b']],abstentions=1)
  self.assertEqual(r['lost_reference_ids'],['ref1']);self.assertEqual(r['recovered_reference_ids'],['ref2']);self.assertEqual(r['changed_events'][0]['fields'],['end']);self.assertEqual(r['baseline_unmatched_detection_ids'],['false']);self.assertFalse(r['automatic_approval'])
  r=compare_identities(['ref1'],old,new,[['ref1','a']],[['ref1','b']])
  self.assertEqual(r['reassigned_matches'][0]['baseline_event_id'],'a')
 def test_rejects_non_one_to_one(self):
  with self.assertRaises(ValueError):compare_identities(['a','b'],{'one':{}},{},[['a','one'],['b','one']],[])
