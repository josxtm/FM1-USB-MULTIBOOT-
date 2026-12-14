import tempfile
import unittest
from pathlib import Path
from td3mo.bank_panel import BankPanel
from td3mo.device import VirtualDevice
from td3mo.track import SCHEMA, compile_bank, compile_track, clocked_track
from td3mo.track_audio import render_trace
from td3mo.vendor.commander_protocol import Pattern, Step, Time, encode_pattern, decode_pattern, msg_pattern
from td3mo.virtual import ACK, frame


def pattern(*steps, triplet=False):
    return dict(steps=list(steps), triplet=triplet)


def note(pitch, **kwargs):
    return dict(time='note', note=pitch, **kwargs)


class BankPanelTests(unittest.TestCase):
    def setUp(self):
        self.p = BankPanel()
        self.p.select_mode('pattern_write')

    def test_all_64_slots(self):
        for g in range(4):
            for s in range(16):
                self.p.select_pattern(g,s)
                self.assertEqual(len(self.p.read_pattern()['steps']),16)
        self.assertEqual(len(VirtualDevice.from_snapshot(self.p.bank_snapshot()).export_bank()),7872)

    def test_all_encodable_pitches(self):
        for pitch in range(24,61):
            self.p.write_pattern(pattern(note(pitch,accent=True,slide=True)))
            step=self.p.read_pattern()['steps'][0]
            self.assertEqual((step['note'],step['accent'],step['slide']),(pitch,True,True))
        self.p.select_mode('pattern_play')
        self.assertEqual(self.p.preview()['midi'][0],[0,144,60,110])

    def test_snapshot_and_disk_roundtrip(self):
        self.p.select_pattern(3,15)
        self.p.write_pattern(pattern(note(43),dict(time='tie'),dict(time='rest'),triplet=True))
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'snapshot.json'; self.p.save_bank(f)
            restored=BankPanel.load_bank(f)
            restored.select_pattern(3,15)
            self.assertEqual(restored.read_pattern(),self.p.read_pattern())
            self.assertEqual(restored.bank_snapshot(),self.p.bank_snapshot())
            with self.assertRaises(FileExistsError): self.p.save_bank(f)

    def test_invalid_is_atomic(self):
        before=self.p.bank_snapshot()
        for bad in (pattern(note(23)),pattern(note(61)),pattern(dict(time='rest',accent=True)),pattern(dict(time='tie',slide=True)),pattern(note(True)),pattern()):
            with self.assertRaises(ValueError): self.p.write_pattern(bad)
            self.assertEqual(self.p.bank_snapshot(),before)

    def test_slot_isolation_and_config(self):
        d=VirtualDevice(); d.exchange(frame(0x1b,b'\x02'))
        p=BankPanel(d.snapshot()); p.select_mode('pattern_write'); p.select_pattern(2,7)
        p.write_pattern(pattern(note(36)))
        after=VirtualDevice.from_snapshot(p.bank_snapshot())
        self.assertEqual(after.config,d.config)
        for a in d.slots:
            if a!=(2,7): self.assertEqual(after.slots[a],d.slots[a])
        self.assertNotEqual(after.slots[2,7],d.slots[2,7])

    def test_marker_reserved_and_hidden_steps(self):
        d=VirtualDevice()
        steps=[Step(note=0),Step(time=Time.REST),Step(note=7,slide=True)]+[Step(time=Time.REST)]*13
        raw=encode_pattern(Pattern(steps=steps,length=2))
        raw[0:2]=[10,3]; raw[102:104]=[4,9]
        self.assertEqual(d.exchange(msg_pattern(0,0,raw)),ACK)
        p=BankPanel(d.snapshot()); p.select_mode('pattern_write'); p.write_pattern(pattern(note(40),dict(time='rest')))
        updated=VirtualDevice.from_snapshot(p.bank_snapshot()).slots[0,0]
        self.assertEqual(list(updated[:2]),[10,3]); self.assertEqual(list(updated[102:104]),[4,9])
        self.assertEqual(decode_pattern(updated).steps[2],decode_pattern(raw).steps[2])

    def test_noop_preserves_wire_image(self):
        d=VirtualDevice(); raw=encode_pattern(Pattern(steps=[Step(note=0)]+[Step(time=Time.REST)]*15,length=1))
        raw[0:2]=[9,7]; raw[34:36]=[8,0]
        d.exchange(msg_pattern(0,0,raw)); p=BankPanel(d.snapshot()); p.select_mode('pattern_write')
        before=p.bank_snapshot(); p.write_pattern(pattern(note(36))); self.assertEqual(p.bank_snapshot(),before)
        with self.assertRaises(ValueError): p.write_pattern(pattern(note(36),dict(time='rest',slide=True)))

    def test_read_is_copy(self):
        p=self.p.read_pattern(); p['steps'][0]['time']='note'
        self.assertNotEqual(p,self.p.read_pattern())

    def test_bank_track_after_edit(self):
        self.p.write_pattern(pattern(note(36,slide=True)))
        self.p.select_pattern(0,1); self.p.write_pattern(pattern(note(43,accent=True),dict(time='rest'),triplet=True))
        t=dict(schema=SCHEMA,entries=[dict(group=0,slot=0,repeats=1),dict(group=0,slot=1,repeats=1)])
        self.p.select_mode('track_write'); self.p.write_track(t); self.p.select_mode('track_play')
        self.assertEqual(compile_bank(t,VirtualDevice.from_snapshot(self.p.bank_snapshot())),compile_track(*self.p.plan()))
        r=self.p.preview(); self.assertEqual(sum(s['samples'] for s in r['segments']),22000)
        self.assertEqual(r['midi'][:3],[[0,144,36,80],[6000,144,43,110],[6000,128,36,0]])
        events=[[0,0xfa,'midi_usb']]+[[i*1000,0xf8,'midi_usb'] for i in range(22)]+[[22000,0xfc,'midi_usb']]
        external=clocked_track(*self.p.plan(),events,22000,source='midi_usb')
        external['sample_rate']=48000
        self.assertEqual(external,r)
        wav,report=render_trace(r,48000,'reference',controls={'sub':.5})
        self.assertEqual(report['wav_sha256'],'ad03f97ac8771951c9fe226aa963087f4e5952f8a6c83ab3bec2b84ab21f76c3')
        self.assertEqual(report['clipped_samples'],0)
        self.assertEqual(len(wav),44044)

    def test_transport_interlock_and_snapshot_scope(self):
        self.p.write_pattern(pattern(note(36)))
        self.p.select_mode('pattern_play'); self.p.select_clock('midi_din')
        self.p.receive(0,0xfa,'midi_din'); self.p.receive(0,0xf8,'midi_din')
        before=self.p.bank_snapshot()
        with self.assertRaises(ValueError): self.p.write_pattern(pattern(note(40)))
        self.assertEqual(self.p.bank_snapshot(),before)
        restored=BankPanel(before)
        self.assertFalse(restored.state()['running']); self.assertEqual(restored.state()['clock'],'internal')
