"""Regression of Note Off delivery bookkeeping, with memory-only sinks."""
import unittest

from recovery import Recovery
from test_recovery import Bridge, Monitor
from test_steppa_s07 import A, B, profile, route

class FaultBridge(Bridge):
    def __init__(self):
        super().__init__()
        self.fail_role = None
        self.failures = 0
        self.attempts = []
        self.lose_identity = False

    def send(self, role, message):
        self.attempts.append((role,message))
        if role == self.fail_role and message[0] & 0xF0 == 0x80 and self.failures:
            self.failures -= 1
            if self.lose_identity:
                self.broken = True
            raise OSError("injected send error")
        super().send(role,message)

class ReleaseRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.now=0
        self.bridges=[]
        p=profile()
        p["routes"].append(dict(route(p),destination=B))
        def create(_):
            bridge=FaultBridge()
            self.bridges.append(bridge)
            return bridge
        self.r=Recovery(p,create,Monitor,now=lambda:self.now)
        self.r.step()
        self.now=300_000_000
        self.r.command(dict(action="arm",expected_revision=0))
        self.old=self.bridges[-1]
        self.old.queue=[("minilab",(0x90,60,90))]
        self.r.step()

    @staticmethod
    def releases(entries):
        return [(role,msg) for role,msg in entries if msg[0] & 0xF0 == 0x80]

    def test_transient_note_off_only_retries_pending_release(self):
        self.old.fail_role=B
        self.old.failures=1
        self.old.queue=[("minilab",(0x80,60,32))]
        self.r.step()
        self.assertEqual(self.r.phase,"waiting")
        self.assertEqual(self.releases(self.old.attempts),[
            (A,(0x80,60,32)),(B,(0x80,60,32)),(B,(0x80,60,0))])
        self.assertEqual(self.r.shutdown_errors,[])

    def test_partial_panic_does_not_repeat_delivered_off(self):
        self.old.fail_role=B
        self.old.failures=1
        with self.assertRaises(ValueError):
            self.r.command(dict(action="panic"))
        self.assertEqual(self.r.phase,"waiting")
        self.assertEqual(self.releases(self.old.attempts),[
            (A,(0x80,60,0)),(B,(0x80,60,0)),(B,(0x80,60,0))])

    def test_generation_loss_reports_and_does_not_replay_new_generation(self):
        self.old.fail_role=B
        self.old.failures=1
        self.old.lose_identity=True
        self.old.queue=[("minilab",(0x80,60,32))]
        self.r.step()
        self.assertEqual(self.releases(self.old.attempts),[(A,(0x80,60,32)),(B,(0x80,60,32))])
        self.assertEqual(self.r.status().get("unresolved_note_releases"),1)
        self.now+=2_000_000_000
        self.r.step()
        self.assertEqual(self.r.phase,"disarmed")
        self.assertEqual(self.bridges[-1].attempts,[])
        self.now+=300_000_000
        self.r.command(dict(action="arm",expected_revision=self.r.revision))
        self.assertEqual(self.releases(self.bridges[-1].attempts),[])
        self.assertFalse(self.r.status()["running"])

    def test_permanent_failure_keeps_uncertainty_visible(self):
        self.old.fail_role=B
        self.old.failures=2
        with self.assertRaises(ValueError):
            self.r.command(dict(action="panic"))
        self.assertEqual(self.r.status().get("unresolved_note_releases"),1)
        self.assertEqual(self.releases(self.old.attempts),[
            (A,(0x80,60,0)),(B,(0x80,60,0)),(B,(0x80,60,0))])
        self.assertTrue(self.old.closed)

if __name__=="__main__":
    unittest.main()
