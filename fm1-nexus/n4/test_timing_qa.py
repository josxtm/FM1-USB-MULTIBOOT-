import hashlib,json,os,pathlib,shutil,subprocess,sys,tempfile,unittest
CLI=pathlib.Path(__file__).with_name("timing_qa.py").resolve()
SOURCES=pathlib.Path(os.environ["NEXUS_TIMING_SOURCES"]).resolve()
class ScalarTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)
        self.sources=self.root/"sources";shutil.copytree(SOURCES,self.sources)
    def tearDown(self):self.temp.cleanup()
    def case(self,**changes):
        return {"frames":44100,"rate":44100,"onset":"0","end":"0.5","duration":None,**changes}
    def call(self,cases=None,raw=None,status="SCALAR_DIAGNOSTIC_COMPLETE",code=0):
        p=self.root/"probe.json"
        if raw is None:raw=json.dumps({"schema":"fm1.nexus.scalar-clock/v1","classification":"SYNTHETIC_CLOCK_ONLY","cases":cases})
        p.write_text(raw)
        before=p.read_bytes()
        result=subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(CLI),
            "--workspace",str(self.root),"--sources",str(self.sources),"probe.json"],
            capture_output=True,timeout=12)
        self.assertEqual(result.returncode,code,result.stderr);d=json.loads(result.stdout)
        self.assertEqual(d["status"],status)
        self.assertEqual(d["admission"],"NOT_GRANTED");self.assertIsNone(d["confidence"])
        self.assertEqual(d["media_processing"],"NOT_EXECUTED")
        self.assertEqual(d["recognizer_selection"],"BLOCKED_FOR_SELECTION")
        self.assertEqual(p.read_bytes(),before)
        return d.get("result")
    def test_signed_zero(self):
        d=self.call([self.case(onset="-0e-07",end="1")])
        r=d["cases"][0];self.assertTrue(r["source_geometry"]["exactEnd"])
        self.assertFalse(r["lexeme_changed"]);self.assertEqual(r["consumer"],"BLOCKED_ALIGNMENT")
    def test_exact_reexpression(self):
        d=self.call([self.case(onset="0.10000000000000000000")])
        r=d["cases"][0];self.assertTrue(r["lexeme_changed"]);self.assertTrue(r["rational_preserved"])
        self.assertEqual(r["source_geometry"]["frames"],[4410,22050])
    def test_half_frame_tie(self):
        d=self.call([self.case(rate=8000,frames=8000,onset="0.0000625",end="0.0001875")])
        r=d["cases"][0]["source_geometry"];self.assertEqual(r["frames"],[1,2])
        self.assertEqual(r["frameErrors"],["-1/2","-1/2"])
    def test_collapsed(self):
        d=self.call([self.case(end="0.000000000000000001")])
        self.assertEqual(d["cases"][0]["consumer"],"FRAME_COLLAPSE")
    def test_informational_duration(self):
        r=self.call([self.case(duration="23")])["cases"][0]
        self.assertEqual(r["parity"],"MATCH")
    def test_invalid_duration(self):
        d=self.call([self.case(duration="-0"),self.case(duration="0")])
        self.assertEqual(d["producer_rejected"],2)
    def test_rational_end_excess(self):
        d=self.call([self.case(end="1.000000000000000001")])
        self.assertEqual(d["cases"][0]["consumer"],"NOT_EXECUTED")
    def test_negative_nonzero(self):
        self.assertEqual(self.call([self.case(onset="-0.0001")])["producer_rejected"],1)
    def test_exponent_outside_profile(self):
        self.assertEqual(self.call([self.case(end="1e-19")])["producer_rejected"],1)
    def test_case_order(self):
        d=self.call([self.case(),self.case(end="0"),self.case(rate=192000,frames=192000,end="1")])
        self.assertEqual([x["ordinal"] for x in d["cases"]],[1,2,3])
        self.assertEqual(d["parity_matches"],2)
    def test_no_extra_fields(self):
        self.call([self.case(track="not admitted")],status="REJECTED",code=2)
    def test_no_number_coercion(self):
        self.call([self.case(end=0.5)],status="REJECTED",code=2)
    def test_duplicate_key(self):
        self.call(raw='{"schema":"fm1.nexus.scalar-clock/v1","schema":"other","classification":"SYNTHETIC_CLOCK_ONLY","cases":[]}',status="REJECTED",code=2)
    def test_case_limit(self):
        self.call([self.case() for _ in range(65)],status="REJECTED",code=2)
    def test_geometry(self):
        self.call([self.case(rate=True)],status="REJECTED",code=2)
    def test_no_injection(self):
        self.call([self.case(end='0,"extra":1')],status="REJECTED",code=2)
    def test_pin_changed(self):
        p=self.sources/"clock.mjs";p.write_bytes(p.read_bytes()+b" ")
        self.call([self.case()],status="BLOCKED",code=3)
    def test_source_absent(self):
        (self.sources/"json.mjs").unlink();self.call([self.case()],status="BLOCKED",code=3)
    def test_sources_intact(self):
        before={p.name:hashlib.sha256(p.read_bytes()).digest() for p in self.sources.iterdir()}
        self.call([self.case()])
        self.assertEqual(before,{p.name:hashlib.sha256(p.read_bytes()).digest() for p in self.sources.iterdir()})
if __name__=="__main__":unittest.main()
