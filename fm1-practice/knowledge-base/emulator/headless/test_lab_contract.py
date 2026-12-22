import json
import unittest
from lab_contract import PROFILES, SCHEMA, example, plan, unique_pairs


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.request = example('native-felucca-184')

    def reject(self, **changes):
        with self.assertRaises(ValueError):
            plan(dict(self.request, **changes))

    def test_all_profiles_plan_only(self):
        for name in PROFILES:
            p = plan(example(name))
            self.assertEqual(p['status'], 'PLANNED_NOT_EXECUTED')
            self.assertEqual(set(p['capabilities'].values()), {'NOT_EXECUTED'})

    def test_deterministic_hash_and_snapshot(self):
        a = plan(self.request)
        self.assertEqual(a, plan(dict(reversed(list(self.request.items())))))
        self.request['events'].append({})
        self.assertEqual(a['request']['events'], [])

    def test_unknown_profile(self): self.reject(profile='auto')
    def test_wrong_mode(self): self.reject(mode='HOST_WASM')
    def test_wrong_engine(self): self.reject(engine_sha256='0'*64)
    def test_wrong_subject(self): self.reject(subject_sha256='0'*64)
    def test_wrong_kind(self): self.reject(subject_kind='APP_WASM')
    def test_unknown_schema(self): self.reject(schema='v2')
    def test_extra_field(self): self.reject(command='hardware')
    def test_no_pcm24_claim(self): self.reject(capabilities=['usb.audio.in.s24le'])
    def test_no_physical_or_wireless(self):
        for cap in ('lineout.electrical', 'bluetooth', 'wifi', 'usb.audio.out'):
            self.reject(capabilities=[cap])
    def test_wasm_not_usb(self):
        with self.assertRaises(ValueError):
            plan(dict(example('workbench-v14'), capabilities=['usb.sysex.read']))
    def test_duplicate_caps(self): self.reject(capabilities=['lcd.ppm', 'lcd.ppm'])
    def test_invalid_duration(self):
        for d in (True, 99, 10001, 100.0): self.reject(duration_ms=d)
    def test_note_and_order(self):
        e = dict(at_ms=100, type='note_on', channel=1, note=60, velocity=100)
        self.assertEqual(plan(dict(self.request, events=[e]))['request']['events'], [e])
        self.reject(events=[e, dict(e, at_ms=99)])
        self.reject(events=[dict(e, velocity=0)])
        self.reject(events=[dict(e, channel=True)])
        self.reject(events=[dict(e, at_ms=2800)])
        self.reject(events=[dict(e, type='sysex')])
        self.reject(events=[e]*65)
    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError): json.loads('{"schema":1,"schema":2}', object_pairs_hook=unique_pairs)


if __name__ == '__main__': unittest.main()
