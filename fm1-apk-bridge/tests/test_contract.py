"""Offline-only checks. No AVD, APK, firmware, USB or MIDI I/O."""
import json
import unittest
from contract import ContractError,validate_trace,validate_caps,read_trace_jsonl

E={"schema":"FAB_TRACE_V1","run_id":"example","session_id":"one","seq":1,"device_id":"A","port":0,"direction":"TX","mono_ns":1,"bytes_hex":"903c64","source":"SYNTHETIC"}
C={"schema":"FAB_CAPS_V1","profile_id":"pending","admitted":False,"midi_tx":False,"midi_rx":False,"usb_class":False,"audio_capture":False,"lcd_capture":False,"live_clock":False,"evidence":[]}
class ContractTests(unittest.TestCase):
    def test_trace(self): self.assertEqual(validate_trace(E),E)
    def test_unknown_field(self):
        with self.assertRaises(ContractError): validate_trace({**E,"injected":1})
    def test_reject_bad_hex(self):
        for v in ("903","90 3c 64","90GG",""):
            with self.subTest(v=v), self.assertRaises(ContractError): validate_trace({**E,"bytes_hex":v})
    def test_reject_boolean_seq(self):
        with self.assertRaises(ContractError): validate_trace({**E,"seq":True})
    def test_reject_source(self):
        with self.assertRaises(ContractError): validate_trace({**E,"source":"REAL_FM1"})
    def test_capability_default(self): self.assertEqual(validate_caps(C),C)
    def test_capability_without_admission(self):
        with self.assertRaises(ContractError): validate_caps({**C,"midi_tx":True})
    def test_capability_with_evidence(self): self.assertTrue(validate_caps({**C,"admitted":True,"midi_tx":True,"evidence":["verified-source"]})["midi_tx"])
    def test_duplicate_event(self):
        with self.assertRaises(ContractError): read_trace_jsonl([json.dumps(E),json.dumps(E)])
    def test_isolate_session(self): self.assertEqual(len(read_trace_jsonl([json.dumps(E),json.dumps({**E,"session_id":"other"})])),2)
    def test_quota(self):
        with self.assertRaises(ContractError): read_trace_jsonl([json.dumps(E)]*2,1)
if __name__=="__main__": unittest.main()
