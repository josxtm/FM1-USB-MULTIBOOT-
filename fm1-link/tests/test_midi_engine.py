import unittest
import json
from pathlib import Path
from midi_engine import Route, Engine, Clock, validate_message, PPQN, load_profile

def default_engine(master="internal"):
    return Engine([Route("minilab","fm1_a",1,10,cc_allow=(74,71)),
                   Route("minilab","fm1_b",2,3,cc_allow=(74,))],master)

class RoutingTests(unittest.TestCase):
    def test_channel_a(self):
        self.assertEqual(default_engine().receive("minilab",(0x90,60,100)),
                         [("fm1_a",(0x99,60,100))])
    def test_channel_b(self):
        self.assertEqual(default_engine().receive("minilab",(0x91,40,90)),
                         [("fm1_b",(0x92,40,90))])
    def test_wrong_channel(self):
        self.assertEqual(default_engine().receive("minilab",(0x93,60,90)),[])
    def test_note_off(self):
        self.assertEqual(default_engine().receive("minilab",(0x80,60,0)),
                         [("fm1_a",(0x89,60,0))])
    def test_zero_velocity(self):
        self.assertEqual(default_engine().receive("minilab",(0x90,60,0)),
                         [("fm1_a",(0x99,60,0))])
    def test_cc_allow_and_block(self):
        e=default_engine()
        self.assertEqual(e.receive("minilab",(0xB0,74,127)),[("fm1_a",(0xB9,74,127))])
        for cc in (7,120,123):
            self.assertEqual(e.receive("minilab",(0xB0,cc,0)),[])
    def test_pitchbend(self):
        self.assertEqual(default_engine().receive("minilab",(0xE1,0,64)),
                         [("fm1_b",(0xE2,0,64))])
    def test_program_change_default_block(self):
        self.assertEqual(default_engine().receive("minilab",(0xC0,42)),[])
    def test_sysex_and_sensing_block(self):
        for msg in [(0xF0,0x01,0xF7),(0xFE,),(0xFF,),(0xF2,0,0)]:
            self.assertEqual(default_engine().receive("minilab",msg),[])
    def test_bad_bytes(self):
        for msg in [(),(0x90,60),(0x90,128,100),(0x90,60,-1),(0xF8,1),(60,100),(True,)]:
            with self.subTest(msg=msg),self.assertRaises(ValueError):
                validate_message(msg)
    def test_fm_notes_never_echo(self):
        self.assertEqual(default_engine().receive("fm1_a",(0x90,60,100)),[])
    def test_only_selected_master(self):
        e=default_engine("fm1_a")
        self.assertEqual(e.receive("minilab",(0xF8,)),[])
        self.assertEqual(e.receive("internal",(0xFA,)),[])
        self.assertEqual(e.receive("fm1_b",(0xFC,)),[])
        self.assertEqual(e.receive("fm1_a",(0xFA,)),[("fm1_b",(0xFA,))])
        self.assertTrue(e.running)
        self.assertEqual(e.receive("fm1_a",(0xFC,)),[("fm1_b",(0xFC,))])
        self.assertFalse(e.running)
    def test_internal_clock_and_transport(self):
        e=default_engine()
        for status in (0xFA,0xF8,0xFC,0xFB):
            self.assertEqual(e.receive("internal",(status,)),[(d,(status,)) for d in ("fm1_a","fm1_b")])
        self.assertTrue(e.running)
    def test_panic(self):
        self.assertEqual(default_engine().panic(),
            [("fm1_a",(0xB9,64,0)),("fm1_a",(0xB9,123,0)),
             ("fm1_b",(0xB2,64,0)),("fm1_b",(0xB2,123,0))])
    def test_invalid_route(self):
        for args in [("fm1_a","fm1_b",1,1),("minilab","fm1_a",0,1),("minilab","fm1_b",1,17)]:
            with self.assertRaises(ValueError): Route(*args)
        with self.assertRaises(ValueError): Route("minilab","fm1_a",1,1,kinds=(0x90,))
        with self.assertRaises(ValueError): Route("minilab","fm1_a",1,1,cc_allow=(123,))
    def test_duplicate_route(self):
        route=Route("minilab","fm1_a",1,1)
        with self.assertRaises(ValueError): Engine([route,route])
    def test_unknown_master(self):
        with self.assertRaises(ValueError): Engine(master="other")

class ClockTests(unittest.TestCase):
    def test_125_bpm_period(self):
        c=Clock(125)
        c.start(100)
        self.assertEqual(c.poll(99),None)
        self.assertEqual(c.poll(100),(0xF8,))
        self.assertEqual(c.deadline(),20_000_100)
        self.assertEqual(c.poll(20_000_099),None)
        self.assertEqual(c.poll(20_000_100),(0xF8,))
    def test_long_run_no_accumulated_rounding(self):
        c=Clock(137)
        start=7_000_000_000
        c.start(start)
        count=137*PPQN*60
        # exact one-hour deadline, without sleep
        for _ in range(count):
            self.assertEqual(c.poll(c.deadline()),(0xF8,))
        self.assertEqual(c.deadline(),start+3600*10**9)
        self.assertEqual(c.skipped,0)
    def test_stall_no_burst(self):
        c=Clock(125)
        c.start(0)
        self.assertEqual(c.poll(100_000_000),(0xF8,))
        self.assertEqual(c.skipped,5)
        self.assertIsNone(c.poll(100_000_000))
        self.assertEqual(c.deadline(),120_000_000)
    def test_stop_restart(self):
        c=Clock()
        c.start(0)
        c.stop()
        self.assertIsNone(c.poll(1_000_000_000))
        c.start(1_000_000_000)
        self.assertEqual(c.poll(1_000_000_000),(0xF8,))
    def test_tempo_change(self):
        c=Clock(125)
        c.start(0)
        c.poll(0)
        c.set_tempo(100,10_000_000)
        self.assertEqual(c.deadline(),20_000_000)
        c.poll(20_000_000)
        self.assertEqual(c.deadline(),45_000_000)
    def test_tempo_bounds(self):
        for value in (0,39,241,"nan","inf","bad"):
            with self.assertRaises(ValueError): Clock(value)
        for value in (40,240,"125.5"): Clock(value)

class ProfileTests(unittest.TestCase):
    def test_example_profile(self):
        data=json.loads((Path(__file__).resolve().parents[1]/"profile.example.json").read_text())
        engine,clock=load_profile(data)
        self.assertEqual(engine.master,"internal")
        self.assertEqual(clock.period,20_000_000)
        self.assertEqual(engine.receive("minilab",(0x90,60,100)),[("fm1_a",(0x90,60,100))])
        self.assertEqual(engine.receive("minilab",(0xB0,74,127)),[])
    def test_output_collision(self):
        with self.assertRaises(ValueError):
            Engine([Route("minilab","fm1_a",1,1),Route("minilab","fm1_a",2,1)])
    def test_invalid_profile(self):
        for data in ({}, {"master":"internal","bpm":125,"routes":{}},
                     {"master":"internal","bpm":125,"routes":[{}]}):
            with self.assertRaises(ValueError): load_profile(data)
    def test_invalid_transport(self):
        with self.assertRaises(ValueError): Engine().transport("internal",0xFF)

if __name__ == "__main__":
    unittest.main()
