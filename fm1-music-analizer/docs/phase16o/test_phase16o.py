from argparse import Namespace
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import capture
import compare

class Test306(unittest.TestCase):
    def test_bad_wave_not_admitted(self):
        with tempfile.TemporaryDirectory() as d:
            wrong=Path(d)/"mix.wav"
            wrong.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError,"congelada"):
                capture.verify(wrong,"mix")

    def test_routes_and_duplicates_retained(self):
        row=(0.,.5,36,90)
        result=Namespace(tracks=[
            Namespace(is_drum=False,notes=[row,row,(-.1,.4,36,80)]),
            Namespace(is_drum=True,notes=[row])])
        out=capture.serialize(result,"example")
        self.assertEqual(len(out["grouped"]),3)
        self.assertEqual(len(out["drums_route"]),1)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"stock.json"
            p.write_text(json.dumps(out))
            self.assertEqual(compare.stock_census(p,1.),
              {"note_route":3,"drum_route":1,"outside_physical_rule":1})

    def test_partial_mix_has_no_false_positive_or_precision_label(self):
        rows=[(33,0.,.12),(33,.24,.36),(34,.48,.6)]
        bars,bad,stats=compare.expand.project(rows,(28,47),126,30.476191,1/44100)
        s={"target_wave_sha256":compare.assess.MIX,"clock_wave_sha256":compare.assess.MIX,
           "band":"grave","state":"DIAGNOSTIC","clock":{"bpm":126},"frames":1344000,
           "sample_rate":44100,"bars":bars,"bad_bars":bad,"stats":stats,"stock":rows,
           "candidates":[]}
        with patch.object(compare.assess,"reference",return_value=rows[:2]):
            out=compare.coverage(s,None)
        self.assertEqual(out["attack"],{"correct":2,"reference_commands":2,"omitted_commands":0})
        self.assertEqual(out["stock_in_band"],3)
        self.assertNotIn("unmatched_emitted",out["grid"])

    def test_no_mix_score_if_clock_abstains(self):
        s=dict(target_wave_sha256=compare.assess.MIX, clock_wave_sha256=compare.assess.MIX,
               state="ABSTAIN_CLOCK",clock=None)
        self.assertEqual(compare.coverage(s,None),{"state":"NO_COMPARABLE_CLOCK"})

    def test_no_solo_reference_scoring_for_mix(self):
        s=dict(band="grave",target_wave_sha256=compare.assess.MIX)
        with self.assertRaises(ValueError):
            compare.assess.evaluate(s,None)

    def test_scientific_pitch_convention(self):
        from manual_html import name
        self.assertEqual(name(60),"Do4")
        self.assertEqual(name(61),"Do♯4")
        self.assertEqual(name(69),"La4")
        with self.assertRaises(ValueError):
            name(128)
