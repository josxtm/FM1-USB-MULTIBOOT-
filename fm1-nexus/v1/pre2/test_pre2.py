import hashlib,json,os,pathlib,shutil,subprocess,sys,tempfile,unittest
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));import doctor
CLI=P/"nexus_v1.py"
ROOT=pathlib.Path(os.environ["NEXUS_PRE2_ROOT"]).resolve()
class Pre2Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)
        for f in doctor.REQUIRED:
            q=self.root/f;q.parent.mkdir(parents=True,exist_ok=True)
            q.write_bytes(("fixture:"+f).encode())
        self.entries=[{"path":f,"bytes":(self.root/f).stat().st_size,"sha256":hashlib.sha256((self.root/f).read_bytes()).hexdigest()} for f in sorted(doctor.REQUIRED)]
    def tearDown(self):self.temp.cleanup()
    def manifest(self,entries=None,**changes):
        doc={"schema":doctor.SCHEMA,"version":doctor.VERSION,"entries":self.entries if entries is None else entries,**changes}
        raw=json.dumps(doc).encode();(self.root/"DISTRIBUTION.json").write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()
    def cli(self,*args,code=0,status=None):
        r=subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(CLI),*args],capture_output=True,timeout=45)
        self.assertEqual(r.returncode,code,r.stderr);out=json.loads(r.stdout)
        if status:self.assertEqual(out["status"],status)
        return out
    def check(self,pin,code=0,status="PACKAGE_CONTENT_MATCHED"):
        out=self.cli("doctor","--package-root",str(self.root),"--manifest-sha256",pin,code=code,status=status)
        self.assertEqual(out["production_admission"],"NOT_GRANTED")
        self.assertEqual(out["signature"],"NOT_VERIFIED")
        return out
    def test_exact_package(self):
        out=self.check(self.manifest());self.assertEqual(out["verified_members"],len(self.entries))
        self.assertEqual(out["extra_members"],"NOT_CHECKED");self.assertEqual(out["backend_execution"],"NOT_EXECUTED")
    def test_wrong_trusted_pin(self):self.manifest();self.check("0"*64,3,"BLOCKED")
    def test_modified_manifest(self):
        pin=self.manifest();p=self.root/"DISTRIBUTION.json";p.write_bytes(p.read_bytes()+b" ")
        self.check(pin,3,"BLOCKED")
    def test_wrong_version(self):self.check(self.manifest(version="future"),2,"REJECTED")
    def test_missing_required_entry(self):self.check(self.manifest(self.entries[1:]),2,"REJECTED")
    def test_missing_file(self):
        pin=self.manifest();(self.root/self.entries[-1]["path"]).unlink();self.check(pin,2,"PACKAGE_MISMATCH")
    def test_altered_file(self):
        pin=self.manifest();p=self.root/self.entries[0]["path"];raw=p.read_bytes()
        p.write_bytes(bytes([raw[0]^1])+raw[1:]);self.check(pin,2,"PACKAGE_MISMATCH")
    def test_duplicate_case(self):
        item=dict(self.entries[0]);item["path"]=item["path"].swapcase()
        self.check(self.manifest(self.entries+[item]),2,"REJECTED")
    def test_traversal(self):
        self.check(self.manifest(self.entries+[{"path":"fixtures/../secret.json","bytes":1,"sha256":"0"*64}]),2,"REJECTED")
    def test_symlink(self):
        pin=self.manifest();p=self.root/self.entries[-1]["path"];p.unlink();p.symlink_to(self.root/self.entries[0]["path"]);self.check(pin,2,"PACKAGE_MISMATCH")
    def test_oversize_declared(self):
        e=[dict(x) for x in self.entries];e[0]["bytes"]=doctor.MAX_FILE+1
        self.check(self.manifest(e),2,"REJECTED")
    def test_no_unknown_group(self):self.cli("shell","ls",code=2,status="REJECTED")
    def test_info(self):
        self.assertEqual(self.cli("info")["groups"],["core","history","guide","timing","catalog","envelope","doctor"])
    def test_core_route(self):self.cli("core","emu","profiles",status="DECLARED_NOT_EXECUTED")
    def test_history_route(self):
        self.cli("history","--workspace",str(ROOT/"fixtures/history"),"requests","public-request-results.json",status="HISTORICAL_SNAPSHOT_MATCHED")
    def test_guide_route(self):
        self.cli("guide","--workspace",str(ROOT/"fixtures/guide"),"html","template.html",status="STATIC_INSPECTED")
    def test_timing_route(self):
        self.cli("timing","--workspace",str(ROOT/"fm1-nexus/n4/evidence"),"--sources",str(ROOT/"fixtures/timing"),"scalar-fixture.json",status="SCALAR_DIAGNOSTIC_COMPLETE")
    def test_catalog_route(self):
        self.cli("catalog","--workspace",str(ROOT/"fixtures/catalog"),"summary",status="SNAPSHOT_MATCHED")
    def test_envelope_route(self):
        self.cli("envelope","--workspace",str(ROOT/"inputs"),"core.json",status="METADATA_INSPECTED")
    def test_no_modification(self):
        pin=self.manifest();before={p.relative_to(self.root):hashlib.sha256(p.read_bytes()).digest() for p in self.root.rglob("*") if p.is_file()}
        self.check(pin)
        self.assertEqual(before,{p.relative_to(self.root):hashlib.sha256(p.read_bytes()).digest() for p in self.root.rglob("*") if p.is_file()})
if __name__=="__main__":unittest.main()
