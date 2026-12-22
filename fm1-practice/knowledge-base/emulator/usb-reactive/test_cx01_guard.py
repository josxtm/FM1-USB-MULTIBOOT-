import importlib.util, unittest, sys, json
from unittest.mock import patch
class Sock:
    def __init__(self, result): self.result=result; self.closed=False; self.sent=0
    def settimeout(self,t): pass
    def close(self,timeout=1): self.closed=True
    def send(self,s):
        req=json.loads(s); m=req['method']; self.sent+=m=='FM1.sendUsbMidi'; self.reply=json.dumps({'id':req['id'],'result':self.result if m=='FM1.sendUsbMidi' else {'state':'ready','generation':1,'dropped':0}})
    def recv(self): return self.reply
spec=importlib.util.spec_from_file_location('transport',sys.argv.pop(1)); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Guard(unittest.TestCase):
    def run_case(self,result,ok=False):
        s=Sock(result)
        with patch.object(m.websocket,'create_connection',return_value=s):
            t=m.Transport()
            if ok: t.send(b'\xf0\x01\xf7'); self.assertFalse(t.closed)
            else:
                with self.assertRaises(ConnectionError): t.send(b'\xf0\x01\xf7')
                self.assertTrue(t.closed); self.assertTrue(s.closed)
                with self.assertRaises(ConnectionError): t.send(b'\xf0\x01\xf7')
            self.assertEqual(s.sent,1)
    def test_exact(self): self.run_case({'accepted':3},True)
    def test_short(self): self.run_case({'accepted':2})
    def test_zero(self): self.run_case({'accepted':0})
    def test_excess(self): self.run_case({'accepted':4})
    def test_missing(self): self.run_case({})
    def test_null(self): self.run_case(None)
    def test_float(self): self.run_case({'accepted':3.0})
    def test_string(self): self.run_case({'accepted':'3'})
    def test_bool(self): self.run_case({'accepted':True})
    def test_negative(self): self.run_case({'accepted':-1})
unittest.main()
