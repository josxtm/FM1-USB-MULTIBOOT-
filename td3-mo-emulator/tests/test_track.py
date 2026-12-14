import unittest
from td3mo.track import SCHEMA, compile_track, encode_track, decode_track, internal_track, clocked_track, Transport


def track(*rows):
    return dict(schema=SCHEMA, entries=[dict(group=g,slot=s,repeats=n) for g,s,n in rows])


def note(n, **kwargs):
    return dict(time='note',note=n,**kwargs)


class TrackTests(unittest.TestCase):
    def setUp(self):
        self.p = {(0,0):dict(steps=[note(36,slide=True)],triplet=False),
                  (0,1):dict(steps=[note(43,accent=True),dict(time='rest')],triplet=True)}
        self.t = track((0,0,1),(0,1,1))

    def test_roundtrip(self):
        self.assertEqual(decode_track(encode_track(self.t)),self.t)
        with self.assertRaises(ValueError): decode_track(b'{"schema":"a","schema":"b","entries":[]}')

    def test_provenance(self):
        plan=compile_track(track((0,0,2),(0,1,1)),self.p)
        self.assertEqual([(r['slot'],r['repeat'],r['index'],r['ticks']) for r in plan],[(0,0,0,6),(0,1,0,6),(1,0,0,8),(1,0,1,8)])
        plan[0]['step']['note']=99
        self.assertEqual(self.p[0,0]['steps'][0]['note'],36)

    def test_mixed_timing_and_slide(self):
        r=internal_track(self.t,self.p)
        self.assertEqual(sum(s['samples'] for s in r['segments']),22000)
        self.assertTrue(r['completed'])
        self.assertEqual(r['midi'][:3],[[0,144,36,80],[6000,144,43,110],[6000,128,36,0]])
        self.assertEqual(r['midi'][-1],[10000,128,43,0])
        self.assertFalse(r['hardware_access'])

    def test_fractional_clock(self):
        r=internal_track(track((0,1,17)),self.p,bpm=137,sample_rate=44100)
        self.assertEqual(sum(s['samples'] for s in r['segments']),round(17*16*60*44100/(137*24)))

    def test_tie_across_pattern(self):
        p={(0,0):dict(steps=[note(36)],triplet=False),(0,1):dict(steps=[dict(time='tie')],triplet=False)}
        r=internal_track(self.t,p)
        self.assertEqual(r['midi'],[[0,144,36,80],[9000,128,36,0]])

    def test_stop_continue(self):
        events=[[0,250,'midi_din'],[0,248,'midi_din'],[1000,248,'midi_din'],[1500,252,'midi_din'],[2000,248,'midi_din'],[3000,251,'midi_din']]+[[i,248,'midi_din'] for i in [3000,4000,5000,6000,7000]]
        r=clocked_track(self.t,self.p,events,10000)
        self.assertEqual(r['midi'],[[0,144,36,80],[1500,128,36,0],[7000,144,43,110],[10000,128,43,0]])
        self.assertFalse(r['completed'])

    def test_source_filter(self):
        r=clocked_track(self.t,self.p,[[0,250,'midi_din'],[0,248,'midi_din']],4000,source='midi_usb')
        self.assertEqual(r['midi'],[])
        r=clocked_track(self.t,self.p,[[0,250,'midi_usb'],[0,248,'midi_usb']],4000,source='midi_usb')
        self.assertEqual(r['midi'],[[0,144,36,80],[4000,128,36,0]])

    def test_restart_and_completion(self):
        t=Transport(track((0,0,1)),self.p)
        t.receive(0,250,'midi_din')
        for i in range(6): t.receive(i,248,'midi_din')
        self.assertEqual(t.position,1)
        self.assertFalse(t.receive(6,248,'midi_din')['gate'])
        self.assertFalse(t.running)
        t.receive(7,251,'midi_din'); self.assertFalse(t.running)
        t.receive(8,250,'midi_din'); self.assertEqual(t.position,0)
        self.assertTrue(t.receive(9,248,'midi_din')['trigger'])

    def test_invalid(self):
        for t in (track(),track((4,0,1)),track((0,0,0)),track((0,2,1))):
            with self.assertRaises(ValueError): compile_track(t,self.p)
        with self.assertRaises(ValueError): clocked_track(self.t,self.p,[[2,250,'midi_din'],[1,248,'midi_din']],10)
        with self.assertRaises(ValueError): clocked_track(self.t,self.p,[[0,0x90,'midi_din']],10)
        with self.assertRaises(ValueError): internal_track(self.t,self.p,bpm=0)

    def test_no_resurrect_tie_after_stop(self):
        p={(0,0):dict(steps=[note(36),dict(time='tie')],triplet=False)}
        t=Transport(track((0,0,1)),p)
        t.receive(0,250,'midi_din')
        for i in range(6): t.receive(i,248,'midi_din')
        self.assertFalse(t.receive(6,252,'midi_din')['gate'])
        t.receive(7,251,'midi_din')
        self.assertFalse(t.receive(8,248,'midi_din')['gate'])

    def test_duplicate_clock_tick(self):
        t=Transport(self.t,self.p)
        t.receive(0,250,'midi_din')
        t.receive(0,248,'midi_din')
        with self.assertRaises(ValueError): t.receive(0,248,'midi_din')
        self.assertEqual(t.phase,1)

    def test_continue_after_full_gate_completion(self):
        t=Transport(track((0,0,1)),self.p,gate_ratio=1)
        t.receive(0,250,'midi_din')
        for i in range(6): t.receive(i,248,'midi_din')
        self.assertTrue(t.gate)
        self.assertFalse(t.receive(6,251,'midi_din')['gate'])
        self.assertFalse(t.running)
