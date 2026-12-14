import json
import unittest
from contract import ContractError, validate_trace
from trace_v2 import validate_v2, read_session, SOURCES
E = dict(schema='FAB_TRACE_V2', run_id='r', session_id='s', device_id='A', port=0, seq=1, direction='TX', mono_ns=100, bytes_hex='903c64', source='SYNTHETIC', transport='fixture', clock_id='host')
class Tests(unittest.TestCase):
    def read(self,*events,limit=64):
        return read_session(map(json.dumps,events),run_id='r',session_id='s',routes={('A',0),('B',0)},max_events=limit)
    def test_sources(self):
        for source,transport in SOURCES.items():
            self.assertEqual(validate_v2(dict(E,source=source,transport=transport))['source'],source)
    def test_legacy_rejects_v2(self):
        with self.assertRaises(ContractError): validate_trace(E)
    def test_no_mutation(self): self.assertEqual(validate_v2(E),E)
    def test_wrong_transport(self):
        with self.assertRaises(ContractError): validate_v2(dict(E,source='REAL_APK_VIRTUAL',transport='usb'))
    def test_bad_hex(self):
        with self.assertRaises(ContractError): validate_v2(dict(E,bytes_hex='9g'))
    def test_extra_field(self):
        with self.assertRaises(ContractError): validate_v2(dict(E,extra=True))
    def test_bad_clock(self):
        with self.assertRaises(ContractError): validate_v2(dict(E,clock_id=' '))
    def test_duplicate(self):
        with self.assertRaises(ContractError): self.read(E,E)
    def test_wrong_session(self):
        with self.assertRaises(ContractError): self.read(dict(E,session_id='other'))
    def test_wrong_run(self):
        with self.assertRaises(ContractError): self.read(dict(E,run_id='other'))
    def test_wrong_route(self):
        with self.assertRaises(ContractError): self.read(dict(E,device_id='C'))
    def test_two_routes(self): self.assertEqual(len(self.read(E,dict(E,device_id='B',seq=2))),2)
    def test_quota(self):
        with self.assertRaises(ContractError): self.read(E,dict(E,seq=2),limit=1)
    def test_clock_regression(self):
        with self.assertRaises(ContractError): self.read(E,dict(E,seq=2,mono_ns=99))
    def test_separate_clocks(self): self.assertEqual(len(self.read(E,dict(E,seq=2,mono_ns=1,clock_id='android'))),2)
    def test_mixed_provenance(self):
        with self.assertRaises(ContractError): self.read(E,dict(E,seq=2,source='REAL_USB',transport='usb'))
    def test_duplicate_key(self):
        with self.assertRaises(ContractError): read_session([json.dumps(E)[:-1]+',"seq":2}'],run_id='r',session_id='s',routes={('A',0)})
    def test_line_limit(self):
        with self.assertRaises(ContractError): read_session([' '*16385],run_id='r',session_id='s',routes={('A',0)})
if __name__=='__main__': unittest.main()
