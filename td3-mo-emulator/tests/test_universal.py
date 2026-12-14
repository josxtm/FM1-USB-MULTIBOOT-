import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from td3mo import interop, run, universal

BASE = Path(__file__).resolve().parents[1]
REQUEST = BASE / 'fixtures/diagnostic.json'
SCENARIO = BASE / 'fixtures/td3-dj-002-scenario.json'
ORACLE = BASE / 'fixtures/td3-dj-002-expected.json'


class ScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fm1 = os.getenv('TD3_FM1_CONTRACT')
        cls.link = os.getenv('TD3_LINK_SOURCE')
        if not (cls.fm1 and cls.link):
            raise unittest.SkipTest('pinned FM1 and LINK sources not provided')
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.session = Path(temp.name) / 'session'
        run.execute(REQUEST, cls.session)
        cls.pin = interop.sha((cls.session / 'report.json').read_bytes())

    def setUp(self):
        self.scenario = json.loads(SCENARIO.read_bytes())
        self.expected = json.loads(ORACLE.read_bytes())

    def evaluate(self, **kw):
        return universal.evaluate(**(dict(scenario=self.scenario, session=self.session,
                                         request=REQUEST, report_pin=self.pin,
                                         fm1_path=self.fm1, link_path=self.link) | kw))

    def test_scenario_clock_start_stop_and_no_echo(self):
        out = self.evaluate()
        link = out['link']
        self.assertEqual((out['sample_rate'], out['samples']), (48000, 96000))
        self.assertEqual(link['fm1_sinks']['fm1_a'], link['fm1_sinks']['fm1_b'])
        for trace in link['fm1_sinks'].values():
            self.assertEqual(trace[0], self.expected['start'])
            self.assertEqual(trace[-1], self.expected['stop'])
            self.assertEqual(trace[1:-1], [[t, 248] for t in range(0, 96000, 1000)])
        self.assertEqual(link['td3_lab_transport'][0], [0, 250, True, 0])
        self.assertEqual(link['td3_lab_transport'][-1], [96000, 252, False, 96])
        self.assertEqual(link['link_clock_max_error_samples'], 0)
        self.assertIsNot(link['fm1_sinks']['fm1_a'], link['fm1_sinks']['fm1_b'])
        self.assertEqual(out['physical_tx_attempts'], 0)
        self.assertFalse(out['cho_registered'])

    def test_connection_and_practice_stay_diagnostic(self):
        out = self.evaluate()
        c = out['connection']
        self.assertEqual(c['states'][:2], self.expected['cv_gate_first_two'])
        self.assertFalse(c['states'][-1]['gate'])
        self.assertEqual(c['pulse_samples'], list(range(0, 96000, 1000)))
        self.assertFalse(c['electrical_levels_verified'])
        self.assertIn('filter_fm_in', c['unsupported'])
        self.assertEqual(out['practice']['steps'], json.loads(REQUEST.read_bytes())['steps'])
        self.assertEqual(out['practice']['status'], 'NOT_AN_IMPORT_FORMAT')
        midi = out['link']['td3_pattern_midi']
        self.assertEqual([x['bytes'] for x in midi if x['sample'] == 6000],
                         self.expected['slide_note_overlap'])

    def test_fm1_plans_identical_and_unregistered_td3_rejected(self):
        fm1 = universal.exact_source(self.fm1, 'fm1')
        before = {name: fm1.plan(fm1.example(name)) for name in fm1.PROFILES}
        out = self.evaluate()['emulator_lab']
        self.assertEqual(len(before), 9)
        self.assertEqual(before, {name: fm1.plan(fm1.example(name)) for name in fm1.PROFILES})
        for role in ('fm1_a', 'fm1_b'):
            self.assertEqual(out['fm1'][role], fm1.plan(self.scenario['subjects'][role]))
        self.assertFalse(out['td3']['fm1_v1_eligible'])
        with self.assertRaises(ValueError):
            fm1.plan(self.scenario)
        with self.assertRaises(ValueError):
            fm1.plan(dict(fm1.example('native-v15'), profile=universal.PROFILE))

    def test_reject_unsafe_routes_ports_mismatched_clocks_and_guesses(self):
        paths = [
            (('clock','master'), 'fm1_a'), (('clock','ppqn'), 48),
            (('clock','bpm'), 121), (('subjects','fm1_a','duration_ms'), 2050),
            (('subjects','td3','capabilities'), ['filter_in']),
            (('subjects','td3','capabilities'), ['filter_fm_in']),
            (('subjects','td3','capabilities'), ['gate.volts']),
            (('subjects','td3','profile'), 'auto'),
            (('subjects','td3','request_sha256'), '0' * 64),
            (('subjects','fm1_a','profile'), universal.PROFILE),
            (('subjects','td3','hardware_access'), True),
            (('cho_destination',), 'td3'),
            (('subjects','fm1_c'), {}),
        ]
        for path, value in paths:
            with self.subTest(path=path, value=value):
                changed = copy.deepcopy(self.scenario)
                target = changed
                for field in path[:-1]:
                    target = target[field]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    self.evaluate(scenario=changed)

    def test_no_unpinned_upstream_or_report(self):
        with tempfile.TemporaryDirectory() as d:
            fake = Path(d) / 'external.py'
            fake.write_text("raise RuntimeError('must never run')")
            for kw in ({'link_path': fake}, {'fm1_path': fake}, {'report_pin': '0' * 64}):
                with self.subTest(kw=kw), self.assertRaisesRegex(ValueError, 'pin'):
                    self.evaluate(**kw)

    def test_hash_consistent_but_shifted_trace_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            trace = json.loads((self.session / 'trace.json').read_bytes())
            trace['midi_transport'][2][0] += 1
            r = json.loads((self.session / 'report.json').read_bytes())
            (out / 'trace.json').write_text(json.dumps(trace))
            r['artifacts']['trace.json'] = interop.sha((out / 'trace.json').read_bytes())
            (out / 'audio.wav').write_bytes((self.session / 'audio.wav').read_bytes())
            (out / 'report.json').write_text(json.dumps(r))
            with self.assertRaisesRegex(ValueError, 'frozen logical schedule'):
                self.evaluate(session=out, report_pin=interop.sha((out / 'report.json').read_bytes()))

    def test_cli_matches_api(self):
        cmd = [sys.executable, '-B', '-m', 'td3mo.universal', str(SCENARIO), str(self.session),
               str(REQUEST), '--fm1-contract', self.fm1, '--link-source', self.link,
               '--expected-report-sha256']
        result = subprocess.run(cmd + [self.pin], check=True, capture_output=True)
        self.assertEqual(json.loads(result.stdout), self.evaluate())
        fail = subprocess.run(cmd + ['0' * 64], capture_output=True)
        self.assertEqual(fail.returncode, 2)
        self.assertFalse(fail.stdout)

    def test_no_scope_inflation_on_sync(self):
        # 48 clock pulses per quarter for logical Sync is not 48 MIDI ticks per quarter.
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            req = json.loads(REQUEST.read_bytes())
            req['sync_ppq'] = 48
            req['sample_rate'] = 44100  # fractional MIDI tick spacing at 120 BPM
            path = tmp / 'recipe.json'
            path.write_text(json.dumps(req))
            scenario = copy.deepcopy(self.scenario)
            scenario['subjects']['td3']['request_sha256'] = interop.sha(path.read_bytes())
            out = tmp / 'result'
            run.execute(path, out)
            pin = interop.sha((out / 'report.json').read_bytes())
            result = self.evaluate(scenario=scenario, request=path, session=out, report_pin=pin)
            self.assertEqual(len(result['connection']['pulse_samples']), 192)
            self.assertEqual(len(result['link']['fm1_sinks']['fm1_a']), 98)
            self.assertLessEqual(result['link']['link_clock_max_error_samples'], 1)
