import unittest
from alsa_bridge import HarmonicInput

class HarmonicTests(unittest.TestCase):
    def setUp(self):
        self.h=HarmonicInput()
    def row(self,ch=1):return self.h.snapshot()['channels'][ch-1]
    def send(self,*msg,role='minilab'):self.h.observe(role,msg)
    def test_requires_arm(self):
        self.send(0x90,60,100);self.assertEqual(self.row()['notes'],[]);self.assertFalse(self.row()['valid'])
        self.send(0x80,60,0);self.h.arm();self.assertTrue(self.row()['valid'])
    def test_triad_and_release(self):
        self.h.arm()
        for n in (64,67,72):self.send(0x90,n,100)
        self.assertEqual(self.row()['notes'],[64,67,72]);self.send(0x90,72,0);self.assertEqual(self.row()['notes'],[64,67])
    def test_channel_and_role(self):
        self.h.arm();self.send(0x90,60,1,role='fm1_a');self.send(0x91,65,1);self.send(0xF8)
        self.assertEqual(self.row()['notes'],[]);self.assertEqual(self.row(2)['notes'],[65])
    def test_invalid_messages_per_channel(self):
        for message,reason in [((0xE0,1,64),'pitch_bend'),((0xB0,64,127),'unsupported_cc'),((0xB0,101,0),'unsupported_cc'),((0x80,60,0),'unmatched_note_off')]:
            self.h=HarmonicInput();self.h.arm();self.send(*message);self.assertEqual(self.row()['reason'],reason);self.assertFalse(self.row()['valid']);self.assertTrue(self.row(2)['valid'])
            self.send(0x90,60,1);self.assertEqual(self.row()['notes'],[])
    def test_duplicate(self):
        self.h.arm();self.send(0x90,60,1);self.send(0x90,60,1);self.assertEqual(self.row()['reason'],'repeated_note_on')
    def test_reset_and_disable(self):
        self.h.arm();self.send(0xFF);self.assertTrue(all(not r['valid'] for r in self.h.snapshot()['channels']))
        self.h=HarmonicInput();self.h.arm();self.h.disable();self.assertTrue(all(r['reason']=='observer_fault' for r in self.h.snapshot()['channels']))
    def test_assumed_baseline_nonempty(self):
        self.send(0x90,60,1);self.h.arm();self.assertEqual(self.row()['reason'],'baseline_not_empty')
    def test_neutral_controllers(self):
        self.h.arm();self.send(0xE0,0,64);self.send(0xB0,64,0);self.send(0xB0,1,127);self.assertTrue(self.row()['valid'])
    def test_bound_and_snapshot_isolation(self):
        self.h.arm()
        for ch in range(16):
            for n in range(128):self.send(0x90|ch,n,1)
        self.assertEqual(sum(len(x['notes']) for x in self.h.snapshot()['channels']),2048)
        self.row()['notes'].clear();self.assertEqual(len(self.row()['notes']),128)

class SessionIntegration(unittest.TestCase):
    def test_observe_only_after_forwarding_and_no_new_tx(self):
        from alsa_bridge import Session
        from midi_engine import Engine, Route, Clock
        sent=[]
        session=Session(Engine([Route("minilab","fm1_a",1,2)]),Clock(125),lambda d,m:sent.append((d,m)))
        session.start(0,autoplay=False)
        session.harmonic.arm()
        for i,n in enumerate((64,67,72),1):
            session.receive("minilab",(0x90,n,100),i)
        self.assertEqual(sent,[("fm1_a",(0x91,n,100)) for n in (64,67,72)])
        self.assertEqual(session.status()["harmony"]["channels"][0]["notes"],[64,67,72])
        session.receive("minilab",(0x91,60,100),4)
        self.assertEqual(len(sent),3)
        self.assertEqual(session.status()["harmony"]["channels"][1]["notes"],[60])

    def test_observer_failure_does_not_stop_midi(self):
        from alsa_bridge import Session
        from midi_engine import Engine, Route, Clock
        from unittest.mock import Mock
        sent=[]
        session=Session(Engine([Route("minilab","fm1_a",1,1)]),Clock(125),lambda d,m:sent.append((d,m)))
        session.start(0,autoplay=False)
        session.harmonic.arm()
        session.harmonic.observe=Mock(side_effect=RuntimeError("test"))
        session.receive("minilab",(0x90,60,100),1)
        self.assertEqual(sent,[("fm1_a",(0x90,60,100))])
        self.assertFalse(session.status()["harmony"]["channels"][0]["valid"])

if __name__=='__main__':unittest.main(verbosity=2)
