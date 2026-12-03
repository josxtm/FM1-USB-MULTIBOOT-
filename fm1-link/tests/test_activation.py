import unittest
from unittest.mock import Mock
from alsa_bridge import Session
from midi_engine import Engine, Clock, Route
from web_gateway import validate_command

def profile(master="internal"):
    return {"master":master,"bpm":142,"routes":[dict(source="minilab",destination="fm1_b",
        input_channel=1,output_channel=3,kinds=[128,144],cc_allow=[])]}

class ActivationTests(unittest.TestCase):
    def setUp(self):
        self.sent=[]
        self.s=Session(Engine([Route("minilab","fm1_a",1,2)]),Clock(125),
                       lambda d,m:self.sent.append((d,m)))
        self.s.start(0,autoplay=False)
    def apply(self,now=400_000_000,rev=0,p=None):
        return self.s.command({"action":"apply_profile","profile":p or profile(),"expected_revision":rev},now)
    def test_apply_stopped(self):
        status=self.apply()
        self.assertEqual(status["profile_revision"],1)
        self.assertEqual(status["bpm"],142)
        self.assertFalse(status["running"])
        self.assertEqual(self.sent,[("fm1_a",(0xB1,64,0)),("fm1_a",(0xB1,123,0))])
        self.s.receive("minilab",(0x90,60,90),500_000_000)
        self.assertEqual(self.sent[-1],("fm1_b",(0x92,60,90)))
    def test_running_refused(self):
        self.s.command({"action":"start"},1)
        with self.assertRaises(ValueError):self.apply()
        self.assertEqual(self.s.profile_revision,0)
    def test_held_note_and_quiet_window(self):
        self.s.receive("minilab",(0x90,60,90),10)
        with self.assertRaises(ValueError):self.apply()
        self.s.receive("minilab",(0x90,60,0),400_000_000)
        with self.assertRaises(ValueError):self.apply(500_000_000)
        self.assertEqual(self.apply(700_000_000)["profile_revision"],1)
    def test_unrouted_pedal_refused(self):
        self.s.receive("minilab",(0xB7,64,127),1)
        with self.assertRaises(ValueError):self.apply()
        self.s.receive("minilab",(0xB7,64,0),400_000_000)
        self.apply(700_000_000)
    def test_master_change_refused(self):
        with self.assertRaises(ValueError):self.apply(p=profile("fm1_a"))
    def test_stale_revision(self):
        self.apply()
        with self.assertRaises(ValueError):self.apply(rev=0)
        self.assertEqual(self.s.profile_revision,1)
    def test_invalid_profile_no_side_effect(self):
        p=profile();p["routes"][0]["kinds"]=[144]
        with self.assertRaises(ValueError):self.apply(p=p)
        self.assertEqual(self.sent,[])
        self.assertEqual(self.s.status()["bpm"],125)
    def test_send_failure_no_commit(self):
        self.s.send=Mock(side_effect=OSError("lost device"))
        with self.assertRaises(OSError):self.apply()
        self.assertEqual(self.s.profile_revision,0)
        self.assertEqual(self.s.status()["bpm"],125)
    def test_external_master_refused(self):
        s=Session(Engine(master="fm1_a"),Clock(),Mock())
        s.start(0)
        with self.assertRaises(ValueError):
            s.command({"action":"apply_profile","profile":profile(),"expected_revision":0},400_000_000)
    def test_http_validation(self):
        data={"action":"apply_profile","profile":profile(),"expected_revision":0}
        self.assertEqual(validate_command(data)["profile"]["bpm"],142)
        for rev in (True,-1,"0"):
            with self.assertRaises(ValueError):validate_command(dict(data,expected_revision=rev))

if __name__=="__main__":
    unittest.main()
