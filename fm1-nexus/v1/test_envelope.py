import hashlib,json,os,pathlib,subprocess,sys,tempfile,unittest
CLI=pathlib.Path(__file__).with_name("envelope.py").resolve()
INPUTS=pathlib.Path(os.environ["NEXUS_ENVELOPE_INPUTS"]).resolve()
class EnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.work=pathlib.Path(self.temp.name)
    def tearDown(self):self.temp.cleanup()
    def call(self,data,status="METADATA_INSPECTED",code=0):
        raw=data if isinstance(data,bytes) else json.dumps(data).encode()
        p=self.work/"out.json";p.write_bytes(raw)
        r=subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(CLI),
            "--workspace",str(self.work),p.name],capture_output=True,timeout=10)
        self.assertEqual(r.returncode,code,r.stderr)
        out=json.loads(r.stdout);self.assertEqual(out["status"],status)
        self.assertEqual(out["production_admission"],"NOT_GRANTED")
        self.assertEqual(out["source_authenticity"],"NOT_VERIFIED")
        self.assertEqual(out["consumer_ack"],"NOT_RECORDED")
        self.assertEqual(p.read_bytes(),raw)
        return out
    def core(self,**changes):
        return {"schema":"fm1.nexus.result/v1","version":"0.1.0","status":"OK",**changes}
    def test_exact_five_outputs(self):
        for name in ("core","history","guide","timing","catalog"):
            raw=(INPUTS/(name+".json")).read_bytes();out=self.call(raw)
            self.assertEqual(out["adapter_id"],name)
            self.assertEqual(out["source_result_sha256"],hashlib.sha256(raw).hexdigest())
            self.assertEqual(out["reported_disposition"],json.loads(raw)["status"])
    def test_unknown_schema(self):self.call(self.core(schema="unknown"),"BLOCKED",3)
    def test_unknown_version(self):self.call(self.core(version="9.0.0"),"BLOCKED",3)
    def test_unknown_disposition(self):self.call(self.core(status="AUTHORIZED"),"REJECTED",2)
    def test_no_promote_receipt(self):
        x=self.call(self.core(status="RECEIPT_VERIFIED",private_result="private"))
        self.assertEqual(x["reported_disposition"],"RECEIPT_VERIFIED")
        self.assertEqual(x["evidence_verification"],"NOT_EXECUTED")
        self.assertNotIn("private",json.dumps(x))
    def test_source_contradiction(self):self.call(self.core(production_admission="GRANTED"),"REJECTED",2)
    def test_live_contradiction(self):self.call(self.core(live_status="ACTIVE"),"REJECTED",2)
    def test_execution_contradiction(self):self.call(self.core(execution="EXECUTED"),"REJECTED",2)
    def test_no_private_payload(self):
        x=self.call(self.core(payload={"path":"private_example","secret":"placeholder"}))
        self.assertNotIn("private_example",json.dumps(x));self.assertNotIn("placeholder",json.dumps(x))
    def test_nonfinite(self):self.call(b'{"schema":"fm1.nexus.result/v1","version":"0.1.0","status":"OK","value":1e999}',"REJECTED",2)
    def test_duplicate(self):self.call(b'{"schema":"fm1.nexus.result/v1","schema":"other","version":"0.1.0","status":"OK"}',"REJECTED",2)
    def test_complexity(self):self.call(self.core(nested=json.loads("["*34+"0"+"]"*34)),"REJECTED",2)
    def test_exact_byte_identity(self):
        a=json.dumps(self.core()).encode();b=a+b" "
        x=self.call(a);y=self.call(b);self.assertNotEqual(x["source_result_sha256"],y["source_result_sha256"])
    def test_blocked_preserved(self):self.assertEqual(self.call(self.core(status="BLOCKED"))["reported_disposition"],"BLOCKED")
    def test_oversize(self):self.call(self.core(payload="x"*65537),"REJECTED",2)
    def test_invalid_root(self):self.call(b"[]","REJECTED",2)
if __name__=="__main__":unittest.main()
