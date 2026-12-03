import unittest
from unittest.mock import Mock
from recovery import Recovery
from web_gateway import validate_command

def profile():
    return {"master":"internal","bpm":125,"routes":[dict(source="minilab",destination="fm1_a",
        input_channel=1,output_channel=1,kinds=[128,144,176],cc_allow=[64])]}

class Bridge:
    def __init__(self):
        self.sent=[]
        self.queue=[]
        self.closed=False
        self.broken=False
    def send(self,d,m):
        if self.broken: raise OSError("USB lost")
        self.sent.append((d,m))
    def receive(self):
        items=self.queue[:];self.queue.clear()
        return items
    def check(self):
        if self.broken: raise RuntimeError("USB identity changed")
    def close(self): self.closed=True

class Monitor:
    def __init__(self,b): self.b=b
    def start(self): pass
    def close(self): pass
    def assert_healthy(self): self.b.check()

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.time=0
        self.bridges=[]
        def factory(engine):
            b=Bridge();self.bridges.append(b);return b
        self.r=Recovery(profile(),factory,Monitor,now=lambda:self.time)
    def advance(self,ns):
        self.time+=ns;self.r.step()
    def arm(self):
        return self.r.command({"action":"arm","expected_revision":self.r.status()["profile_revision"]})
    def test_initial_disarmed_no_midi(self):
        self.r.step()
        self.assertEqual(self.r.phase,"disarmed")
        b=self.bridges[-1]
        b.queue=[("minilab",(0x90,60,90))]
        self.advance(1)
        self.assertEqual(b.sent,[])
        with self.assertRaises(ValueError): self.arm()
        b.queue=[("minilab",(0x80,60,0))]
        self.advance(1)
        self.advance(300_000_000)
        state=self.arm()
        self.assertEqual(state["recovery_state"],"ready")
        self.assertFalse(state["running"])
        self.assertNotIn(("fm1_a",(0xFA,)),b.sent)
        b.queue=[("minilab",(0x90,62,90))]
        self.advance(1)
        self.assertEqual(b.sent[-1],("fm1_a",(0x90,62,90)))
    def test_recovery_retains_profile_no_resume(self):
        self.r.step();self.advance(300_000_000);self.arm()
        p=profile();p["bpm"]=142;p["routes"][0]["output_channel"]=3
        self.r.command({"action":"apply_profile","profile":p,"expected_revision":0})
        self.r.command({"action":"start"})
        old=self.bridges[-1];old.broken=True
        count=len(old.sent)
        self.advance(1)
        self.assertTrue(old.closed)
        self.assertEqual(len(old.sent),count)
        self.assertEqual(self.r.phase,"waiting")
        self.assertFalse(self.r.status()["running"])
        self.assertEqual(self.r.status()["bpm"],142)
        self.assertEqual(self.r.status()["profile_revision"],2)
        with self.assertRaises(ValueError): self.r.command({"action":"start"})
        self.advance(1_999_999_999);self.assertEqual(len(self.bridges),1)
        self.advance(1);new=self.bridges[-1]
        self.assertEqual(self.r.phase,"disarmed")
        self.assertEqual(new.sent,[])
        self.advance(300_000_000)
        with self.assertRaises(ValueError): self.r.command({"action":"arm","expected_revision":0})
        self.arm()
        self.assertFalse(self.r.status()["running"])
        new.queue=[("minilab",(0x90,60,100))]
        self.advance(1)
        self.assertEqual(new.sent[-1],("fm1_a",(0x92,60,100)))
    def test_retry_backoff(self):
        self.r.open_bridge=Mock(side_effect=RuntimeError("USB absent"))
        self.r.step();self.r.step()
        self.assertEqual(self.r.open_bridge.call_count,1)
        self.advance(2_000_000_000)
        self.assertEqual(self.r.open_bridge.call_count,2)
        self.assertEqual(self.r.phase,"waiting")
    def test_disarmed_close_silent(self):
        self.r.step();b=self.bridges[-1]
        self.r.close()
        self.assertTrue(b.closed);self.assertEqual(b.sent,[])
    def test_send_failure_recovers(self):
        self.r.step();self.advance(300_000_000);self.arm()
        b=self.bridges[-1]
        b.send=Mock(side_effect=ValueError("driver error"))
        with self.assertRaises(ValueError): self.r.command({"action":"start"})
        self.assertEqual(self.r.phase,"waiting")
        self.assertTrue(b.closed)
    def test_external_master_rejected(self):
        p=profile();p["master"]="fm1_a"
        with self.assertRaises(ValueError): Recovery(p,Mock(),Mock())
    def test_arm_validation(self):
        self.assertEqual(validate_command({"action":"arm","expected_revision":0})["action"],"arm")
        for rev in (True,-1,None):
            with self.assertRaises(ValueError):validate_command({"action":"arm","expected_revision":rev})

if __name__=="__main__":
    unittest.main()
