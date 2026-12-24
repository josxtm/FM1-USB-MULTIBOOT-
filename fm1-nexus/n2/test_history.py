import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile, unittest
CLI = pathlib.Path(__file__).with_name("nexus_history.py").resolve()
ROOT = pathlib.Path(os.environ["NEXUS_E05_FIXTURES"]).resolve()
class TestHistory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.workspace = pathlib.Path(self.tmp.name)
        for f in ROOT.glob("*.json"):
            shutil.copyfile(f,self.workspace/f.name)
    def tearDown(self):
        self.tmp.cleanup()
    def call(self, kind, file, status="HISTORICAL_SNAPSHOT_MATCHED", code=0):
        r = subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(CLI),
            "--workspace",str(self.workspace),kind,file],capture_output=True,timeout=10)
        self.assertEqual(r.returncode,code,r.stderr)
        d=json.loads(r.stdout)
        self.assertEqual(d["status"],status)
        for k,v in {"fresh_execution":"NOT_EXECUTED","physical":"NOT_EXECUTED",
            "receipt_verification":"NOT_EXECUTED","live_status":"UNKNOWN",
            "production_admission":"NOT_GRANTED"}.items():self.assertEqual(d[k],v)
        return d
    def test_requests_exact(self):
        r=self.call("requests","public-request-results.json")
        d=json.loads((self.workspace/"public-request-results.json").read_bytes())
        self.assertEqual(len(r["observations"]),2)
        for a,b in zip(r["observations"],d["cases"]):
            s=b["result"]
            self.assertEqual(a["run_id"],b["run_id"])
            self.assertEqual(a["job_id"],b["job_id"])
            self.assertEqual(a["request_sha256"],s["request_sha256"])
            self.assertEqual(a["reported_receipt_sha256"],s["receipt_sha256"])
            self.assertEqual(a["reported_capabilities"],s["capabilities"])
    def test_profiles_exact(self):
        r=self.call("profiles","hosted-profile-matrix.json")
        d=json.loads((self.workspace/"hosted-profile-matrix.json").read_bytes())
        self.assertEqual(len(r["reported_profiles"]),4)
        self.assertEqual(len(r["historical_remaining"]),5)
        self.assertIsNone(r["reported_profiles"][0]["reported_capabilities"])
        self.assertEqual(r["historical_remaining"],d["remaining"])
        for p in r["reported_profiles"][1:]:
            self.assertEqual(p["reported_capabilities"], d["matrix"][p["profile"]]["capabilities"])
    def test_panel_not_exercised(self):
        r=self.call("profiles","hosted-profile-matrix.json")
        p=next(x for x in r["reported_profiles"] if x["profile"]=="pocket-v15")
        self.assertEqual(p["reported_capabilities"]["panel.input"],"NOT_EXERCISED")
    def test_tap_not_usb(self):
        r=self.call("profiles","hosted-profile-matrix.json")
        p=next(x for x in r["reported_profiles"] if x["profile"]=="native-v15")
        self.assertIn("audio.tap.s16le",p["reported_capabilities"])
        self.assertNotIn("usb.audio.in.s16le",p["reported_capabilities"])
    def test_changed_bytes(self):
        f=self.workspace/"public-request-results.json";f.write_bytes(f.read_bytes()+b" ")
        self.call("requests",f.name,"BLOCKED",3)
    def test_wrong_kind(self):
        self.call("requests","hosted-profile-matrix.json","BLOCKED",3)
    def test_no_fallback(self):
        self.call("requests","absent.json","REJECTED",2)
    def test_no_absolute(self):
        self.call("requests",str(self.workspace/"public-request-results.json"),"REJECTED",2)
    def test_no_escape(self):
        self.call("requests","../public-request-results.json","REJECTED",2)
    def test_no_symlink(self):
        (self.workspace/"sym").symlink_to("public-request-results.json")
        self.call("requests","sym","REJECTED",2)
    def test_no_fifo(self):
        os.mkfifo(self.workspace/"fifo")
        self.call("requests","fifo","REJECTED",2)
    def test_no_write(self):
        before={p.name:(p.stat().st_mtime_ns,hashlib.sha256(p.read_bytes()).hexdigest()) for p in self.workspace.iterdir()}
        self.call("requests","public-request-results.json")
        self.call("profiles","hosted-profile-matrix.json")
        self.assertEqual(before,{p.name:(p.stat().st_mtime_ns,hashlib.sha256(p.read_bytes()).hexdigest()) for p in self.workspace.iterdir()})
    def test_no_submit(self):
        self.call("submit","public-request-results.json","REJECTED",2)
    def test_oversized(self):
        (self.workspace/"large").write_bytes(b"x"*65537)
        self.call("requests","large","REJECTED",2)
if __name__=="__main__":unittest.main()
