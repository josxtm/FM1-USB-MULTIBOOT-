import json
import http.client
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock
from profile_store import DraftStore, normalize_profile
from web_gateway import Gateway

def profile():
    return {"master":"internal","bpm":125,"routes":[
        {"source":"minilab","destination":"fm1_a","input_channel":1,"output_channel":2,
         "kinds":[128,144,176],"cc_allow":[74,71]}]}

class StoreTests(unittest.TestCase):
    def test_roundtrip_and_active_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            active=p/"profile.json"
            active.write_text("unchanged")
            s=DraftStore(p)
            self.assertIsNone(s.read())
            self.assertEqual(s.write(profile()),normalize_profile(profile()))
            self.assertEqual(s.read(),normalize_profile(profile()))
            self.assertEqual(active.read_text(),"unchanged")
            self.assertEqual(s.path.stat().st_mode&0o777,0o600)
    def test_invalid_does_not_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=DraftStore(tmp)
            s.write(profile())
            bad=profile();bad["routes"][0]["kinds"]=[144]
            with self.assertRaises(ValueError):s.write(bad)
            self.assertEqual(s.read(),normalize_profile(profile()))
    def test_duplicate_channels(self):
        p=profile();p["routes"].append(dict(p["routes"][0]))
        with self.assertRaises(ValueError):normalize_profile(p)
    def test_cc_validation(self):
        for value in ([74,74],[120],[True],["74"],[None]):
            p=profile();p["routes"][0]["cc_allow"]=value
            with self.assertRaises(ValueError):normalize_profile(p)
    def test_invalid_bpm(self):
        for value in (True,"125",float("nan"),241):
            p=profile();p["bpm"]=value
            with self.assertRaises(ValueError):normalize_profile(p)
    def test_limits(self):
        p=profile();p["routes"]*=33
        with self.assertRaises(ValueError):normalize_profile(p)
    def test_public_directory_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);p.chmod(0o755)
            with self.assertRaises(PermissionError):DraftStore(p)
    def test_symlink_read_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);s=DraftStore(p)
            target=p/"active";target.write_text("unchanged")
            s.path.symlink_to(target)
            with self.assertRaises(OSError):s.read()
            s.write(profile())
            self.assertEqual(target.read_text(),"unchanged")

class DraftHTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.call=Mock()
        self.server=Gateway(("127.0.0.1",0),"a"*43,self.call,drafts=DraftStore(self.tmp.name))
        self.thread=threading.Thread(target=self.server.serve_forever,kwargs={"poll_interval":.01},daemon=True);self.thread.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join(1);self.tmp.cleanup()
    def req(self,method,data=None,auth=True):
        c=http.client.HTTPConnection(*self.server.server_address,timeout=3)
        try:
            headers={"Content-Type":"application/json"}
            if auth:headers["Authorization"]="Bearer "+"a"*43
            c.request(method,"/api/draft",None if data is None else json.dumps(data),headers)
            res=c.getresponse()
            return res.status,json.loads(res.read())
        finally:c.close()
    def test_stage_and_read_no_live_command(self):
        self.assertEqual(self.req("GET"),(200,{"ok":True,"profile":None}))
        self.assertEqual(self.req("POST",profile())[0],200)
        self.assertEqual(self.req("GET")[1]["profile"],normalize_profile(profile()))
        self.call.assert_not_called()
    def test_auth_and_invalid(self):
        self.assertEqual(self.req("GET",auth=False)[0],401)
        self.assertEqual(self.req("POST",profile(),auth=False)[0],401)
        self.assertEqual(self.req("POST",{"bad":1})[0],400)
        self.call.assert_not_called()
    def test_no_store(self):
        self.server.drafts=None
        self.assertEqual(self.req("GET")[0],503)
        self.assertEqual(self.req("POST",profile())[0],503)
    def test_large_request(self):
        self.assertEqual(self.req("POST",{"data":"a"*17000})[0],400)

if __name__=="__main__":
    unittest.main()
