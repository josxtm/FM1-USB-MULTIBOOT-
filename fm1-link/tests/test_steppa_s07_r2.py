"""STEPPA STOP while idle: memory sinks only; no ALSA or USB."""
import unittest
from test_steppa_s07 import A, B, make, profile, route
from test_steppa_s07_r1 import ReleaseRecoveryTests

class IdleStopTests(unittest.TestCase):
    def two_roles(self):
        p=profile()
        p["routes"].append(dict(route(p),destination=B))
        return make(p)

    def test_idle_active_and_repeated_stop(self):
        s,sent=self.two_roles()
        s.receive("minilab",(0x90,60,90),1)
        self.assertFalse(s.engine.running)
        s.command({"action":"stop"},2)
        expected=[(A,(0x90,60,90)),(B,(0x90,60,90)),(A,(0x80,60,0)),(B,(0x80,60,0))]
        self.assertEqual(sent,expected)
        self.assertEqual(s.steppa.active_notes,set())
        s.command({"action":"stop"},3)
        s.receive("minilab",(0x80,60,32),4)
        self.assertEqual(sent,expected)
        self.assertFalse(s.engine.running)

    def test_running_stop_preserves_transport_and_releases(self):
        s,sent=self.two_roles()
        s.command({"action":"start"},1)
        s.receive("minilab",(0x90,60,90),2)
        sent.clear()
        s.command({"action":"stop"},3)
        self.assertEqual(sent,[(A,(0xFC,)),(B,(0xFC,)),(A,(0x80,60,0)),(B,(0x80,60,0))])
        self.assertFalse(s.engine.running)

    def test_idle_local_cc_stop(self):
        p=profile()
        p["steppa"]["transport"]=[{"channel":14,"cc":119,"action":"stop"}]
        s,sent=make(p)
        s.receive("minilab",(0x90,60,90),1)
        s.receive("minilab",(0xBD,119,127),2)
        s.receive("minilab",(0xBD,119,127),3)
        self.assertEqual(sent,[(A,(0x90,60,90)),(A,(0x80,60,0))])

    def test_idle_generic_unchanged(self):
        p=profile()
        del p["steppa"]
        s,sent=make(p)
        s.receive("minilab",(0x90,60,90),1)
        sent.clear()
        s.command({"action":"stop"},2)
        self.assertEqual(sent,[])

    def test_jam_silent(self):
        s,sent=make(profile("jam-diagnostic"))
        with self.assertRaises(ValueError):
            s.command({"action":"stop"},1)
        self.assertEqual(sent,[])

class IdleStopRecoveryTests(unittest.TestCase):
    def test_idle_stop_partial_failure_retries_pending_only(self):
        case=ReleaseRecoveryTests()
        case.setUp()
        case.old.fail_role=B
        case.old.failures=1
        self.assertFalse(case.r.status()["running"])
        with self.assertRaises(ValueError):
            case.r.command({"action":"stop"})
        self.assertEqual(case.r.phase,"waiting")
        self.assertEqual(case.releases(case.old.attempts),[
            (A,(0x80,60,0)),(B,(0x80,60,0)),(B,(0x80,60,0))])
        self.assertEqual(case.r.status()["unresolved_note_releases"],0)
        self.assertTrue(case.old.closed)

if __name__=="__main__":
    unittest.main()
