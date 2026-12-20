import tempfile, unittest
from guarded import Store, PROFILE, plan, sha, Invalid, B
from test_integrated import send
class Cancel(unittest.TestCase):
 def test_abort_after_csw(self):
  base=bytes(8*B); changes={1:b'x'*B}; view,_,ph=plan(base,changes)
  with tempfile.TemporaryDirectory() as d:
   with Store(d,base,profile=PROFILE,create=True) as s:
    t=s.begin('a'*64,sha(view),ph); send(t,changes); t.abort()
    with self.assertRaises(Invalid): t.publish()
    self.assertIsNone(s.receipt('a'*64)); self.assertEqual(s.image,base)
   with Store(d,base,profile=PROFILE) as s:
    self.assertEqual(s.image,base); self.assertIsNone(s.receipt('a'*64))
 def test_cancel_preserves_prior_commit(self):
  base=bytes(8*B)
  with tempfile.TemporaryDirectory() as d:
   with Store(d,base,profile=PROFILE,create=True) as s:
    ch={1:b'x'*B}; v,_,ph=plan(base,ch); t=s.begin('a'*64,sha(v),ph); send(t,ch); receipt=t.publish()
    ch={1:b'y'*B}; v2,_,ph=plan(v,ch); t=s.begin('b'*64,sha(v2),ph); send(t,ch); t.abort()
    with self.assertRaises(Invalid): t.publish()
   with Store(d,base,profile=PROFILE) as s:
    self.assertEqual(s.image,v); self.assertEqual(s.receipt('a'*64),receipt); self.assertIsNone(s.receipt('b'*64))
