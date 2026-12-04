import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from enroll_usb import EnrollmentGateway
from headless_session import save_config,read_config,wait_worker,stop_worker,SESSION
from test_enroll_usb import sample,payload,TOKEN
from enroll_usb import enroll

def profile():
    return {"master":"internal","bpm":125,"routes":[]}

class HeadlessTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        s=sample();self.bindings=enroll(payload(s),s)
    def test_empty_state(self):
        self.assertIsNone(read_config(self.root))
    def test_persistent_session(self):
        result=save_config(self.root,self.bindings,profile())
        self.assertEqual(read_config(self.root),result)
        self.assertEqual((self.root/SESSION).stat().st_mode&0o777,0o600)
    def test_never_overwrite(self):
        first=save_config(self.root,self.bindings,profile())
        new=profile();new["bpm"]=132
        with self.assertRaises(FileExistsError):save_config(self.root,self.bindings,new)
        self.assertEqual(read_config(self.root),first)
        self.assertEqual([p.name for p in self.root.iterdir()],[SESSION])
    def test_invalid_master(self):
        p=profile();p["master"]="fm1_a"
        with self.assertRaises(ValueError):save_config(self.root,self.bindings,p)
        self.assertIsNone(read_config(self.root))
    def test_symlink_refused(self):
        target=self.root/"other";target.write_text("unchanged")
        (self.root/SESSION).symlink_to(target)
        with self.assertRaises(OSError):read_config(self.root)
        with self.assertRaises(FileExistsError):save_config(self.root,self.bindings,profile())
        self.assertEqual(target.read_text(),"unchanged")
    def test_unsafe_permissions_refused(self):
        save_config(self.root,self.bindings,profile())
        (self.root/SESSION).chmod(0o644)
        with self.assertRaises(PermissionError):read_config(self.root)
    def test_worker_must_be_disarmed(self):
        child=Mock();child.poll.return_value=None
        for phase in ("waiting","disarmed"):
            with patch("headless_session.request",return_value={"ok":True,"state":{"recovery_state":phase,"running":False}}):
                self.assertTrue(wait_worker(child,self.root,lambda:False))
        for state in ({"recovery_state":"ready","running":False},{"recovery_state":"disarmed","running":True}):
            with patch("headless_session.request",return_value={"ok":True,"state":state}):
                with self.assertRaises(RuntimeError):wait_worker(child,self.root,lambda:False)
    def test_worker_exit_refused(self):
        child=Mock();child.poll.return_value=1
        with self.assertRaises(RuntimeError):wait_worker(child,self.root,lambda:False)
    def test_stopping_prevents_start(self):
        child=Mock()
        self.assertFalse(wait_worker(child,self.root,lambda:True))
    def test_worker_shutdown(self):
        child=Mock();child.poll.return_value=None
        stop_worker(child)
        child.terminate.assert_called_once();child.wait.assert_called_once_with(timeout=15)
    def test_auth_export_and_explicit_commit(self):
        snap=sample()
        def commit(bindings):save_config(self.root,bindings,profile())
        with EnrollmentGateway(("127.0.0.1",0),TOKEN,lambda:snap,activate=commit) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base="http://127.0.0.1:"+str(server.server_port)
            headers={"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json"}
            def post(path,data,auth=headers):
                with urlopen(Request(base+path,data=json.dumps(data).encode(),headers=auth),timeout=3) as response:
                    return json.load(response)
            try:
                p=payload(snap)
                with self.assertRaises(HTTPError) as err:post("/api/activate",p,{"Content-Type":"application/json"})
                self.assertEqual(err.exception.code,401)
                self.assertFalse(post("/api/enroll",p)["committed"])
                self.assertIsNone(read_config(self.root))
                snap[0]["22:0"]["generation"]="2"
                with self.assertRaises(HTTPError) as err:post("/api/activate",p)
                self.assertEqual(err.exception.code,409)
                self.assertIsNone(read_config(self.root))
                self.assertTrue(post("/api/activate",payload(snap))["committed"])
                self.assertEqual(read_config(self.root)["bindings"],self.bindings)
                with self.assertRaises(HTTPError):post("/api/activate",payload(snap))
            finally:server.shutdown();thread.join(timeout=3)
    def test_standalone_cannot_commit(self):
        snap=sample()
        with EnrollmentGateway(("127.0.0.1",0),TOKEN,lambda:snap) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                req=Request("http://127.0.0.1:"+str(server.server_port)+"/api/activate",
                            data=json.dumps(payload(snap)).encode(),
                            headers={"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json"})
                with self.assertRaises(HTTPError) as err:urlopen(req,timeout=3)
                self.assertEqual(err.exception.code,404)
            finally:server.shutdown();thread.join(timeout=3)

if __name__=="__main__":unittest.main()
