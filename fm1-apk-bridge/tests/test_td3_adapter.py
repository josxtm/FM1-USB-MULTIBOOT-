import unittest
from contract import ContractError
from td3_adapter import prepare,evaluate

def frame(h,t=1,**kw):
    return dict(dict(device_id="a",port=0,clock_id="c",mono_ns=t,midi_hex=h),**kw)

class TD3AdapterTests(unittest.TestCase):
    def plan(self,frames,**kw): return prepare(frames,instance_id="td3-a",**kw)
    def test_notes_clock(self):
        p=self.plan([frame("fa"),frame("903c64"),frame("f8"),frame("803c00"),frame("fc")])
        self.assertEqual(len(p["events"]),5)
        self.assertFalse(p["fm1_v1_eligible"])
    def test_cc(self):
        self.assertEqual(len(self.plan([frame("b04a7f"),frame("b07b00")])["events"]),2)
    def test_bend(self): self.assertEqual(self.plan([frame("e00040")])["events"][0]["midi_hex"],"e00040")
    def test_unsupported(self):
        for h in ("b0017f","f07df7","c001","903c","f9","903c64903d64","913c64",""):
            with self.subTest(h=h),self.assertRaises(ContractError): self.plan([frame(h)])
    def test_mixed(self):
        with self.assertRaises(ContractError): self.plan([frame("f8"),frame("f8",device_id="b")])
    def test_backwards(self):
        with self.assertRaises(ContractError): self.plan([frame("f8",2),frame("f8",1)])
    def test_invalid_channel(self):
        with self.assertRaises(ContractError): self.plan([frame("f8")],channel=True)
    def test_invalid_source(self):
        with self.assertRaises(ContractError): self.plan([frame("f8")],clock_source="usb")
    def test_isolated_model_factory(self):
        class Fixture:
            def __init__(self,config): self.n=0
            def receive(self,msg,source): self.n+=1;return {"n":self.n}
        p=self.plan([frame("f8"),frame("f8")])
        self.assertEqual(evaluate(p,model_factory=Fixture),evaluate(p,model_factory=Fixture))
    def test_tampered(self):
        p=self.plan([frame("f8")]);p["physical_usb"]=True
        with self.assertRaises(ContractError): evaluate(p,model_factory=lambda c:None)
