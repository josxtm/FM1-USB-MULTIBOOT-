import unittest,tempfile
from unittest.mock import patch
from guarded import Store,PROFILE,Invalid,plan,sha,B
class Limits(unittest.TestCase):
 def test_direct_rewrites(self):
  base=bytes(8*B); ch={1:b'x'*B}; v,_,ph=plan(base,ch)
  with tempfile.TemporaryDirectory() as d, Store(d,base,profile=PROFILE,create=True) as s:
   t=s.begin('a'*64,sha(v),ph)
   with self.assertRaises(Invalid):
    for _ in range(65): t.commit(t.token,list(ch.items()))
   self.assertIsNone(s.active); self.assertEqual(s.image,base)
 def test_replay_without_plan_copy(self):
  base=bytes(8*B)
  with tempfile.TemporaryDirectory() as d:
   with Store(d,base,profile=PROFILE,create=True) as s:
    for i in range(8):
     ch={1:bytes([i])*B}; v,_,ph=plan(s.image,ch); t=s.begin(f'{i:064x}',sha(v),ph); t.commit(t.token,list(ch.items())); t.publish()
   with patch('guarded.plan',side_effect=AssertionError('full copy')):
    with Store(d,base,profile=PROFILE) as s: self.assertEqual(s.image,v); self.assertEqual(len(s.receipts),8)
