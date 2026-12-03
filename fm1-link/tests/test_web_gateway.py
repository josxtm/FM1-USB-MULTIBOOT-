import http.client
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock
from web_gateway import Gateway, validate_command, read_token
from alsa_bridge import Session
from midi_engine import Engine, Clock, Route

TOKEN="a"*43
class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.call=Mock(return_value={"ok":True,"state":{"running":False}})
        self.server=Gateway(("127.0.0.1",0),TOKEN,self.call)
        self.thread=threading.Thread(target=self.server.serve_forever,kwargs={"poll_interval":.01},daemon=True)
        self.thread.start()
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(1)
    def req(self,method,path,body=None,auth=True,headers=None):
        h={"Authorization":"Bearer "+TOKEN} if auth else {}
        if body is not None:
            h["Content-Type"]="application/json"
            body=json.dumps(body)
        h.update(headers or {})
        with_connection=http.client.HTTPConnection(*self.server.server_address,timeout=3)
        try:
            with_connection.request(method,path,body,headers=h)
            response=with_connection.getresponse()
            return response.status,response.read(),dict(response.getheaders())
        finally:
            with_connection.close()
    def test_static_assets(self):
        for path in ("/","/app.js","/style.css"):
            status,body,headers=self.req("GET",path,auth=False)
            self.assertEqual(status,200)
            self.assertTrue(body)
            self.assertIn("Content-Security-Policy",headers)
            self.assertEqual(headers["Cache-Control"],"no-store")
        self.call.assert_not_called()
    def test_requires_token(self):
        self.assertEqual(self.req("GET","/api/status",auth=False)[0],401)
        self.assertEqual(self.req("POST","/api/command",{"action":"start"},auth=False)[0],401)
        self.call.assert_not_called()
    def test_wrong_token(self):
        self.assertEqual(self.req("GET","/api/status",headers={"Authorization":"Bearer wrong"})[0],401)
    def test_origin_guard(self):
        self.assertEqual(self.req("POST","/api/command",{"action":"start"},headers={"Origin":"http://evil.example"})[0],403)
        self.assertEqual(self.req("GET","/api/status",headers={"Host":"evil.example"})[0],403)
        self.call.assert_not_called()
    def test_status(self):
        status,body,_=self.req("GET","/api/status")
        self.assertEqual(status,200)
        self.assertFalse(json.loads(body)["state"]["running"])
        self.call.assert_called_once_with({"action":"status"})
    def test_command(self):
        status,_,_=self.req("POST","/api/command",{"action":"bpm","bpm":126.5})
        self.assertEqual(status,200)
        self.call.assert_called_once_with({"action":"bpm","bpm":126.5})
    def test_invalid_or_unknown_command(self):
        for body in ({"action":"shell"},{"action":"bpm","bpm":True},{"action":"bpm","bpm":241},{"action":"start","extra":0}):
            self.assertEqual(self.req("POST","/api/command",body)[0],400)
        self.call.assert_not_called()
    def test_oversized_body(self):
        self.assertEqual(self.req("POST","/api/command",{"action":"start","extra":"a"*1500})[0],400)
        self.call.assert_not_called()
    def test_service_unavailable(self):
        self.call.side_effect=OSError("private path")
        status,body,_=self.req("GET","/api/status")
        self.assertEqual(status,503)
        self.assertNotIn(b"private path",body)
    def test_conflict(self):
        self.call.return_value={"ok":False,"error":"external master"}
        self.assertEqual(self.req("POST","/api/command",{"action":"start"})[0],409)
    def test_path_traversal(self):
        self.assertEqual(self.req("GET","/../control.py",auth=False)[0],404)
        self.call.assert_not_called()

class TokenTests(unittest.TestCase):
    def test_private_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"token"
            p.write_text(TOKEN)
            p.chmod(0o600)
            self.assertEqual(read_token(p),TOKEN)
            p.chmod(0o644)
            with self.assertRaises(PermissionError): read_token(p)
    def test_bad_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"token"
            p.write_text("short")
            p.chmod(0o600)
            with self.assertRaises(ValueError): read_token(p)

class TelemetryTests(unittest.TestCase):
    def test_actual_routes_and_events(self):
        s=Session(Engine([Route("minilab","fm1_a",1,2)]),Clock(125),Mock())
        s.start(0,autoplay=False)
        s.receive("minilab",(0x90,60,100),0)
        data=s.status()
        self.assertEqual((data["received"],data["sent"]),(1,1))
        self.assertEqual(data["routes"][0]["output_channel"],2)
        self.assertEqual(data["recent"][-1]["bytes"],[0x91,60,100])
    def test_bounded_and_no_clock_or_sysex_payload(self):
        s=Session(Engine([Route("minilab","fm1_a",1,1)]),Clock(125),Mock())
        s.start(0)
        for i in range(20): s.receive("minilab",(0x90,60,100),i)
        s.receive("minilab",(0xF0,1,2,0xF7),21)
        s.tick(0)
        data=s.status()
        self.assertEqual(len(data["recent"]),16)
        self.assertTrue(all(e["bytes"][0] not in (0xF8,0xF0) for e in data["recent"]))
        self.assertEqual(data["received"],21)
        self.assertEqual(data["sent"],24)

if __name__=="__main__":
    unittest.main()
