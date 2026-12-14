import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from td3mo import interop, run

BASE = Path(__file__).resolve().parents[1]
REQUEST = BASE/'fixtures/diagnostic.json'
EXPECTED = json.loads((BASE/'fixtures/td3-dj-001-expected.json').read_text())


def exact_external(env, digest):
    value = os.getenv(env)
    if not value:
        raise unittest.SkipTest(f'{env} not supplied; exact external source not tested')
    path = Path(value)
    if interop.sha(path.read_bytes()) != digest:
        raise ValueError(f'{env} differs from pinned upstream')
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


class TestInteroperability(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.temp = Path(tmp.name)
        self.root = self.temp/'session'
        run.execute(REQUEST, self.root)
        self.report = self.root/'report.json'
        self.trace = self.root/'trace.json'
        self.pin = interop.sha(self.report.read_bytes())

    def read(self):
        return interop.inspect(self.root, REQUEST, self.pin)

    def resign_trace(self, edit):
        trace = json.loads(self.trace.read_bytes())
        edit(trace)
        raw = json.dumps(trace).encode()
        self.trace.write_bytes(raw)
        report = json.loads(self.report.read_bytes())
        report['artifacts']['trace.json'] = interop.sha(raw)
        self.report.write_text(json.dumps(report))
        self.pin = interop.sha(self.report.read_bytes())

    def test_connection_logical_ports_fixture(self):
        result = self.read()
        c = result['connection']
        self.assertEqual((result['sample_rate'],result['samples']),(EXPECTED['sample_rate'],EXPECTED['samples']))
        self.assertEqual(c['states'][:2], [EXPECTED['initial_control'],EXPECTED['slide_control']])
        self.assertEqual(c['pulse_samples'][:3],[0,1000,2000])
        self.assertEqual(len(c['pulse_samples']),96)
        self.assertFalse(c['electrical_levels_verified'])
        self.assertIn('filter_fm_in',c['unsupported'])
        self.assertEqual(result['transport_tx_attempts'],EXPECTED['physical_tx'])

    def test_link_midi_fixture_preserves_overlap_and_clock(self):
        e = self.read()['link']['events']
        self.assertEqual([e[0]['sample'],*e[0]['bytes']],EXPECTED['transport_begin'])
        self.assertEqual([e[-1]['sample'],*e[-1]['bytes']],EXPECTED['transport_end'])
        self.assertEqual(sum(m['bytes']==[0xf8] for m in e),EXPECTED['midi_clock_ticks'])
        self.assertEqual([m['bytes'] for m in e if m['sample']==6000 and len(m['bytes'])==3],EXPECTED['slide_midi_at_6000'])

    def test_existing_link_engine_in_memory(self):
        m = exact_external('TD3_LINK_SOURCE','1d9ffcc1799e01f9438464e9918197338e665fec509135d557d54386262e8ced')
        router = m.Engine([m.Route('minilab','fm1_a',1,2)],master='internal')
        for x in self.read()['link']['events']:
            msg = x['bytes']
            self.assertEqual(m.validate_message(msg),tuple(msg))
            if len(msg) == 1:
                self.assertEqual(router.receive('minilab',msg),[])
                self.assertEqual(router.receive('internal',msg),[('fm1_a',tuple(msg)),('fm1_b',tuple(msg))])
            else:
                self.assertEqual(router.receive('minilab',msg),[('fm1_a',(msg[0]+1,*msg[1:]))])
                self.assertEqual(router.receive('fm1_a',msg),[])
        self.assertFalse(router.running)

    def test_existing_fm1_contract_rejects_unregistered_profile(self):
        m = exact_external('TD3_FM1_CONTRACT','c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15')
        self.assertEqual(len(m.PROFILES),9)
        good = m.example('native-felucca-184')
        self.assertEqual(m.plan(good)['status'],'PLANNED_NOT_EXECUTED')
        with self.assertRaises(ValueError):
            m.plan(dict(good,profile='td3-mo'))
        with self.assertRaises(ValueError):
            m.plan(self.read())
        self.assertFalse(self.read()['emulator_lab']['native_v1_eligible'])

    def test_cli_and_wrong_pin(self):
        call = [sys.executable,'-B','-m','td3mo.interop',str(self.root),str(REQUEST),'--expected-report-sha256']
        ok = subprocess.run(call+[self.pin],capture_output=True,check=True)
        self.assertEqual(json.loads(ok.stdout),self.read())
        bad = subprocess.run(call+['0'*64],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertFalse(bad.stdout)

    def test_mutated_artifact_rejected(self):
        self.trace.write_bytes(self.trace.read_bytes()+b' ')
        with self.assertRaisesRegex(ValueError,'artifact hash'):
            self.read()

    def test_sysex_and_bad_time_rejected_even_with_matching_hashes(self):
        for message in ([0,0xf0,0x01,0xf7],[-1,0x90,60,100]):
            with self.subTest(message=message):
                self.resign_trace(lambda x:x['midi_notes'].__setitem__(0,message))
                with self.assertRaises(ValueError):
                    self.read()

    def test_no_physical_promotion(self):
        self.resign_trace(lambda x:x.__setitem__('electrical_levels_verified',True))
        with self.assertRaisesRegex(ValueError,'trace identity'):
            self.read()

    def test_unbalanced_notes(self):
        self.resign_trace(lambda x:x['midi_notes'].pop())
        with self.assertRaisesRegex(ValueError,'unterminated note'):
            self.read()


if __name__ == '__main__':
    unittest.main()
