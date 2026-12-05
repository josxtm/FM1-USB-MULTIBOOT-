import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import json
from recovery import Recovery
from test_recovery import Bridge,Monitor,profile
from test_enroll_usb import sample,payload,TOKEN
from enroll_usb import enroll,EnrollmentGateway
from headless_session import save_config,read_config,read_record,begin_rebind,finish_rebind
from web_gateway import Gateway,validate_command

class RebindTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        s=sample();self.bindings=enroll(payload(s),s)
        save_config(self.root,self.bindings,profile())
        self.now=0
        self.bridges=[]
        def factory(engine):
            b=Bridge();self.bridges.append(b);return b
        self.r=Recovery(profile(),factory,Monitor,now=lambda:self.now)
        self.r.step()
        self.now=300_000_000
    def arm(self):
        self.r.command({"action":"arm","expected_revision":0})
    def prepare(self):
        return self.r.command({"action":"prepare_rebind","expected_revision":self.r.status()["profile_revision"]})
    def test_running_refused(self):
        self.arm();self.r.command({"action":"start"})
        with self.assertRaises(ValueError):self.prepare()
        self.assertEqual(self.r.phase,"ready")
        self.assertFalse(self.bridges[-1].closed)
    def test_held_note_refused(self):
        self.arm()
        self.bridges[-1].queue=[("minilab",(0x90,60,90))]
        self.r.step()
        with self.assertRaises(ValueError):self.prepare()
        self.assertFalse(self.bridges[-1].closed)
    def test_stale_revision_refused(self):
        with self.assertRaises(ValueError):self.r.command({"action":"prepare_rebind","expected_revision":42})
        self.assertEqual(self.r.phase,"disarmed")
    def test_maintenance_no_reconnect(self):
        status=self.prepare()
        self.assertEqual(status["recovery_state"],"maintenance")
        self.assertFalse(status["running"])
        self.assertTrue(self.bridges[-1].closed)
        self.assertEqual(self.bridges[-1].sent,[])
        self.now+=10_000_000_000;self.r.step()
        self.assertEqual(len(self.bridges),1)
        for action in ("start","arm"):
            with self.assertRaises(ValueError):self.r.command({"action":action})
    def test_ready_stopped_releases_ports(self):
        self.arm()
        status=self.prepare()
        self.assertFalse(status["running"])
        self.assertTrue(self.bridges[-1].closed)
        self.assertNotIn(("fm1_a",(0xFA,)),self.bridges[-1].sent)
    def test_cancel_preserves_live_profile(self):
        self.arm()
        p=profile();p["bpm"]=142
        self.r.command({"action":"apply_profile","profile":p,"expected_revision":0})
        begin_rebind(self.root,self.prepare())
        self.assertIsNone(read_config(self.root))
        self.assertEqual(read_record(self.root)["previous"]["profile"]["bpm"],142)
        self.assertEqual(finish_rebind(self.root)["bindings"],self.bindings)
        self.assertEqual(read_config(self.root)["profile"]["bpm"],142)
    def test_commit_new_bindings(self):
        begin_rebind(self.root,self.prepare())
        s=sample();s[0]["22:0"]["slot"]="1-1.4"
        new=enroll(payload(s),s)
        self.assertEqual(finish_rebind(self.root,new)["bindings"],new)
        self.assertEqual(read_config(self.root)["profile"]["bpm"],125)
    def test_failed_replace_preserves_record(self):
        old=read_record(self.root)
        with patch("headless_session.os.replace",side_effect=OSError("disk failure")):
            with self.assertRaises(OSError):begin_rebind(self.root,self.prepare())
        self.assertEqual(read_record(self.root),old)
        self.assertEqual(self.r.phase,"maintenance")
        self.assertEqual([p.name for p in self.root.iterdir()],["session.json"])
    def test_direct_command_not_exposed(self):
        with self.assertRaises(ValueError):validate_command({"action":"prepare_rebind","expected_revision":0})
    def test_authenticated_rebind_endpoint(self):
        calls=[]
        def cb(rev):
            calls.append(rev)
            status=self.r.command({"action":"prepare_rebind","expected_revision":rev})
            begin_rebind(self.root,status)
            return {"ok":True,"reassignment":True}
        with Gateway(("127.0.0.1",0),TOKEN,lambda _:{"ok":False},rebind=cb) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base="http://127.0.0.1:"+str(server.server_port)
            def post(rev,auth=True):
                headers={"Content-Type":"application/json"}
                if auth:headers["Authorization"]="Bearer "+TOKEN
                with urlopen(Request(base+"/api/rebind",data=json.dumps({"expected_revision":rev}).encode(),headers=headers),timeout=3) as res:return json.load(res)
            try:
                with self.assertRaises(HTTPError) as err:post(0,False)
                self.assertEqual(err.exception.code,401);err.exception.close()
                with self.assertRaises(HTTPError) as err:post(True)
                self.assertEqual(err.exception.code,503);err.exception.close()
                self.assertEqual(calls,[])
                self.assertTrue(post(0)["reassignment"])
                self.assertIsNone(read_config(self.root))
            finally:server.shutdown();thread.join(timeout=3)
    def test_authenticated_cancel_endpoint(self):
        begin_rebind(self.root,self.prepare())
        with EnrollmentGateway(("127.0.0.1",0),TOKEN,scan=sample,cancel=lambda:finish_rebind(self.root)) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base="http://127.0.0.1:"+str(server.server_port)
            try:
                with self.assertRaises(HTTPError) as err:
                    urlopen(Request(base+"/api/cancel",data=b"{}",headers={"Content-Type":"application/json"}),timeout=3)
                self.assertEqual(err.exception.code,401);err.exception.close()
                self.assertIsNone(read_config(self.root))
                with urlopen(Request(base+"/api/cancel",data=b"{}",headers={"Content-Type":"application/json","Authorization":"Bearer "+TOKEN}),timeout=3) as res:
                    self.assertTrue(json.load(res)["cancelled"])
                self.assertEqual(read_config(self.root)["bindings"],self.bindings)
            finally:server.shutdown();thread.join(timeout=3)

if __name__=="__main__":unittest.main()
