"""STEPPA S07: all destinations are lists or test doubles, never ALSA/USB."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from alsa_bridge import Session, bindings_state, verify_routes
from headless_session import begin_rebind, finish_rebind, read_config, save_config
from midi_engine import load_profile
from profile_store import DraftStore, normalize_profile
from recovery import Recovery
from steppa_profile import JAM_TTL_NS
from test_recovery import Bridge, Monitor
from web_gateway import validate_command

A, B = "fm1_a", "fm1_b"
ROOT = Path(__file__).resolve().parents[1]
def profile(mode="normal"):
    return json.loads((ROOT / "profiles" / f"steppa-{mode}.example.json").read_text())

def make(p):
    rows = []
    s = Session(*load_profile(p), lambda role, msg: rows.append((role, msg)))
    s.start(0, autoplay=False)
    return s, rows

def route(p, ch=1):
    return next(x for x in p["routes"] if x["input_channel"] == ch)

def bindings():
    return {role: dict(slot=f"1-1.{i}", vid="1234", pid="0001" if i == 1 else "0002",
                       port=label) for i, (role, label) in enumerate(
                           (("minilab", "MiniLab 3 MIDI"), (A, "FM-1"), (B, "FM-1")), 1)}

class SteppaTests(unittest.TestCase):
    def test_normal_pads_notes_velocity_edges_and_no_echo(self):
        p = profile()
        # Explicit user preset: controller pad channel 3 -> STEPPA drums channel 10.
        route(p, 10)["input_channel"] = 3
        s, sent = make(p)
        for msg in [(0x90, 60, 1), (0x90, 64, 127), (0x90, 60, 1),
                    (0x90, 60, 0), (0x80, 60, 10), (0x90, 60, 127),
                    (0x80, 64, 2), (0x92, 36, 90), (0x82, 36, 34),
                    (0x9E, 50, 127), (0xBF, 20, 127), (0xF0, 1, 0xF7)]:
            s.receive("minilab", msg, 1)
        for role in (A, B):
            s.receive(role, (0x90, 60, 10), 1)
        self.assertEqual(sent, [(A, msg) for msg in [(0x90,60,1),(0x90,64,127),
            (0x90,60,0),(0x90,60,127),(0x80,64,2),(0x99,36,90),(0x89,36,34)]])

    def test_mixer_opt_in_one_event_on_press_and_panic_uses_note_off(self):
        p = profile()
        route(p).update(kinds=[128,144,176], cc_allow=[111])
        s, sent = make(p)
        for cc,value in ((111,127),(111,100),(111,0),(111,64),(7,90),(64,127),(123,0)):
            s.receive("minilab", (0xB0,cc,value), 1)
        s.receive("minilab", (0x90,60,90), 2)
        s.command({"action":"panic"},3)
        s.receive("minilab", (0x80,60,0), 4)
        self.assertEqual(sent,[(A,(0xB0,111,127)),(A,(0xB0,111,127)),(A,(0x90,60,90)),(A,(0x80,60,0))])

    def test_one_master_cc_edges_continue_blocked_no_late_burst(self):
        p = profile()
        p["steppa"]["transport"] = [{"channel":14,"cc":118,"action":"start"},
                                     {"channel":14,"cc":119,"action":"stop"}]
        s,sent = make(p)
        for role in ("minilab",A,B):
            for rt in (0xFA,0xF8,0xFB,0xFC):
                s.receive(role,(rt,),1)
        self.assertEqual(sent,[])
        s.receive("minilab",(0xBD,118,127),2,forward=False)
        s.receive("minilab",(0xBD,118,127),2)
        self.assertEqual(sent,[])
        for msg in ((0xBD,118,0),(0xBD,118,127),(0xBD,118,127)):
            s.receive("minilab",msg,3)
        s.tick(1_000_000_000)
        self.assertGreater(s.clock.skipped,0)
        s.receive("minilab",(0xBD,119,127),1_000_000_001)
        s.tick(2_000_000_000)
        self.assertEqual(sent,[(role,(rt,)) for rt in (0xFA,0xF8,0xFC) for role in (A,B)])
        with self.assertRaises(ValueError):
            s.command({"action":"continue"},2_000_000_001)

    def test_unknown_profile_and_reserved_validations_fail_closed(self):
        mutations = [
            lambda p: p.update(master="minilab"),
            lambda p: p["steppa"].update(firmware="1.0.2"),
            lambda p: p["steppa"].update(mode="jam-diagnostic"),
            lambda p: route(p).update(output_channel=16),
            lambda p: route(p).update(input_channel=15),
            lambda p: route(p).update(kinds=[144]),
            lambda p: route(p).update(kinds=[128,144,176],cc_allow=[20]),
            lambda p: p["steppa"].update(transport=[dict(channel=1,cc=1,action="stop")]),
            lambda p: p["steppa"].update(transport=[dict(channel=14,cc=True,action="stop")]),
            lambda p: p["steppa"].update(transport=[dict(channel=14,cc=5,action="continue")]),
        ]
        for change in mutations:
            p = profile();change(p)
            with self.subTest(p=p), self.assertRaises(ValueError):
                normalize_profile(p)

    def test_jam_no_confirmation_no_actions_no_writes(self):
        s,sent = make(profile("jam-diagnostic"))
        for command in ("start","stop","continue","panic","confirm_jam"):
            with self.assertRaises(ValueError):
                s.command({"action":command},0)
            if command == "confirm_jam":
                with self.assertRaises(ValueError):
                    validate_command({"action":command})
        s.receive("minilab",(0xBE,21,127),0)
        s.receive(A,(0xFA,),0)
        s.tick(4_000_000_000)
        self.assertEqual(s.status()["steppa_diagnostics"]["blocked"],1)
        self.assertEqual(s.status()["steppa_diagnostics"]["recent"],[])
        s.shutdown()
        self.assertEqual(sent,[])

    def test_jam_simulated_confirmation_is_scoped_in_time_role_and_generation(self):
        s,sent = make(profile("jam-diagnostic"))
        gate=s.steppa; generation=gate.generation
        self.assertFalse(gate.confirm_simulated(A,object(),"1.0.1","jam",1))
        self.assertFalse(gate.confirm_simulated(A,generation,"1.0.2","jam",1))
        self.assertFalse(gate.confirm_simulated(A,generation,"1.0.1","normal",1))
        self.assertTrue(gate.confirm_simulated(B,generation,"1.0.1","jam",1))
        s.receive("minilab",(0xBE,21,127),1)
        self.assertTrue(gate.confirm_simulated(A,generation,"1.0.1","jam",2))
        inputs = [(0xBE,21,127),(0xBE,21,1),(0xBE,22,127),(0xBE,22,127),
                  (0xBE,22,0),(0x9F,60,100),(0x9F,60,0)]
        for msg in inputs:
            s.receive("minilab",msg,2)
        self.assertEqual([x["value"] for x in s.status()["steppa_diagnostics"]["recent"]],
                         [-1,1,"press","release","press","release"])
        s.receive("minilab",(0x9F,60,100),3)
        s.receive("minilab",(0x8F,60,0),2+JAM_TTL_NS)
        self.assertEqual(s.status()["steppa_diagnostics"]["recent"][-1]["value"],"press")
        self.assertTrue(gate.confirm_simulated(A,generation,"1.0.1","jam",3+JAM_TTL_NS))
        s.receive("minilab",(0x8F,60,0),3+JAM_TTL_NS)
        self.assertEqual(s.status()["steppa_diagnostics"]["recent"][-1]["value"],"press")
        s.shutdown()
        self.assertFalse(gate.confirm_simulated(A,generation,"1.0.1","jam",4+JAM_TTL_NS))
        self.assertEqual(sent,[])

    def test_identity_matching_rejects_external_edges_generation_and_nonmusical_ports(self):
        config = bindings()
        devices={f"{i}:0":dict(row,generation=str(i)) for i,row in enumerate(config.values(),1)}
        ports=set(devices)
        engine,_=load_profile(profile())
        state=bindings_state(config,(devices,set(),ports,ports),engine)
        verify_routes((devices,set(),ports,ports),state,set(),set())
        with self.assertRaises(RuntimeError):
            verify_routes((devices,{("2:0","1:0")},ports,ports),state,set(),set())
        changed={**devices,"2:0":dict(devices["2:0"],generation="5")}
        with self.assertRaises(RuntimeError):
            verify_routes((changed,set(),ports,ports),state,set(),set())
        for label in ("MiniLab 3 MCU/HUI","MiniLab 3 DIN Thru","MiniLab 3 ALV"):
            wrong={**devices,"1:0":dict(devices["1:0"],port=label)}
            with self.assertRaises(ValueError):
                bindings_state({**config,"minilab":dict(config["minilab"],port=label)},
                               (wrong,set(),ports,ports),engine)
        wrong={**devices,"1:0":dict(devices["1:0"],generation="")}
        with self.assertRaises(ValueError):
            bindings_state(config,(wrong,set(),ports,ports),engine)

    def test_hotplug_invalidation_no_old_note_off_or_start_and_revision(self):
        now=0; bridges=[]
        def factory(_):
            bridges.append(Bridge());return bridges[-1]
        r=Recovery(profile(),factory,Monitor,now=lambda:now)
        r.step(); now=300_000_000
        r.command({"action":"arm","expected_revision":0})
        r.command({"action":"start"})
        old=bridges[-1]
        old.queue.append(("minilab",(0x90,60,90)))
        r.step(); tail=old.sent[:]
        old.broken=True; r.step()
        self.assertEqual(old.sent,tail)
        self.assertTrue(old.closed)
        self.assertEqual(r.status()["steppa"]["mode"],"normal")
        now+=2_000_000_000; r.step()
        new=bridges[-1]
        self.assertEqual(new.sent,[])
        self.assertFalse(r.status()["running"])
        with self.assertRaises(ValueError):
            r.command({"action":"arm","expected_revision":0})
        now+=300_000_000
        r.command({"action":"arm","expected_revision":r.revision})
        new.queue.append(("minilab",(0x80,60,0)));r.step()
        self.assertEqual(new.sent,[(A,(0xFC,)),(B,(0xFC,))])
        r.close()

    def test_jam_recovery_cannot_carry_confirmation(self):
        now=0; b=Bridge()
        r=Recovery(profile("jam-diagnostic"),lambda _:b,Monitor,now=lambda:now)
        r.step(); now=300_000_000; r.command({"action":"arm","expected_revision":0})
        gate=r.session.steppa
        generation=gate.generation
        gate.confirm_simulated(A,generation,"1.0.1","jam",now)
        b.broken=True; r.step()
        self.assertFalse(gate.confirm_simulated(A,generation,"1.0.1","jam",now))
        self.assertEqual(b.sent,[])

    def test_draft_persists_without_activation_then_rebind_keeps_policy(self):
        p=profile("jam-diagnostic")
        with TemporaryDirectory() as d:
            draft=DraftStore(d)
            draft.write(p)
            self.assertEqual(DraftStore(d).read(),p)
            self.assertIsNone(read_config(d))
            save_config(d,bindings(),profile())
            self.assertEqual(read_config(d)["profile"]["steppa"]["mode"],"normal")
            begin_rebind(d,dict(p,recovery_state="maintenance",running=False))
            self.assertEqual(finish_rebind(d)["profile"],p)
        s,sent=make(profile())
        s.apply_profile(p,0,300_000_000)
        self.assertEqual(s.status()["steppa"],p["steppa"])
        self.assertEqual(sent,[])
        with self.assertRaises(ValueError):
            s.apply_profile(profile(),0,1_000_000_000)
        s.apply_profile(profile(),1,1_000_000_000)
        self.assertEqual(sent,[])

    def test_malformed_midi_does_not_activate_transport(self):
        s,sent=make(profile())
        for msg in ((0x90,60),(0x90,60,128),(0xF8,0),()):
            with self.assertRaises(ValueError):
                s.receive("minilab",msg,1)
        self.assertEqual(sent,[])


if __name__ == "__main__":
    unittest.main()
