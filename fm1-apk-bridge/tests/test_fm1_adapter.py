"""Offline adapter unit tests; planner stub is NOT the actual FM1 contract."""
import hashlib
import json
import unittest
from contract import ContractError
from fm1_adapter import prepare, MIDI
from test_trace_v2 import E
P={"p":dict(mode="FULL_SYSTEM",engine_sha256="a"*64,subject_sha256="b"*64,subject_kind="FWSC",capabilities=[MIDI,"lcd.ppm"])}
def planner(r):
    return dict(status="PLANNED_NOT_EXECUTED",request=r,request_sha256=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest())
ON=dict(E,mono_ns=1000000000,bytes_hex="9f3c64")
OFF=dict(ON,seq=2,mono_ns=1400000000,bytes_hex="8f3c00")
class AdapterTests(unittest.TestCase):
    def run_plan(self, events=(ON,OFF), **kw):
        opts=dict(profile="p",catalog=P,planner=planner,duration_ms=2000,origin_ns=0,capabilities=[MIDI])
        opts.update(kw)
        return prepare(events,**opts)
    def test_pair(self):
        r=self.run_plan()
        self.assertEqual(r["request"]["events"],[dict(at_ms=1000,type="note_on",channel=16,note=60,velocity=100,transport="usb"),dict(at_ms=1400,type="note_off",channel=16,note=60,velocity=0,transport="usb")])
        self.assertEqual(r["original_trace"],[ON,OFF])
    def test_cc(self):
        with self.assertRaises(ContractError): self.run_plan((dict(ON,bytes_hex="b07b00"),OFF))
    def test_zero_on(self):
        with self.assertRaises(ContractError): self.run_plan((dict(ON,bytes_hex="9f3c00"),OFF))
    def test_incomplete(self):
        with self.assertRaises(ContractError): self.run_plan((dict(ON,bytes_hex="9f3c"),OFF))
    def test_unclosed(self):
        with self.assertRaises(ContractError): self.run_plan((ON,))
    def test_unmatched(self):
        with self.assertRaises(ContractError): self.run_plan((OFF,))
    def test_mixed_clock(self):
        with self.assertRaises(ContractError): self.run_plan((ON,dict(OFF,clock_id="other")))
    def test_mixed_route(self):
        with self.assertRaises(ContractError): self.run_plan((ON,dict(OFF,device_id="B")))
    def test_real(self):
        with self.assertRaises(ContractError): self.run_plan((dict(ON,source="REAL_USB",transport="usb"),OFF))
    def test_window(self):
        with self.assertRaises(ContractError): self.run_plan(duration_ms=1440)
    def test_caps(self):
        with self.assertRaises(ContractError): self.run_plan(capabilities=[MIDI,"usb.midi.bidirectional"])
    def test_profile(self):
        with self.assertRaises(ContractError): self.run_plan(profile="missing")
    def test_fake_receipt(self):
        with self.assertRaises(ContractError): self.run_plan(planner=lambda r:dict(status="CAPTURE_VERIFIED",request=r))
    def test_duplicate(self):
        with self.assertRaises(ContractError): self.run_plan((ON,ON,OFF))
    def test_no_events(self):
        with self.assertRaises(ContractError): self.run_plan(())
