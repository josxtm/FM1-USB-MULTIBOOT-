import unittest
from td3mo.commander_adapter import normalize
from td3mo.virtual import empty_payload
from td3mo.vendor.commander_protocol import Pattern, Step, Time, encode_pattern

class CommanderTests(unittest.TestCase):
    def test_empty(self):
        p = normalize(list(empty_payload()))
        self.assertEqual(len(p["steps"]),16)
        self.assertTrue(all(s["time"]=="rest" for s in p["steps"]))
    def test_packed(self):
        p = Pattern(steps=[Step(note=0,slide=True),Step(time=Time.REST),Step(note=7,accent=True)]+[Step(time=Time.REST)]*13,length=3)
        n=normalize(encode_pattern(p))
        self.assertEqual([x["time"] for x in n["steps"]],["note","rest","note"])
        self.assertEqual([n["steps"][i]["note"] for i in [0,2]],[36,43])
        self.assertTrue(n["steps"][0]["slide"])
        self.assertTrue(n["steps"][2]["accent"])
