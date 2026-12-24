import hashlib, json, os, pathlib, shutil, stat, subprocess, sys, tempfile, unittest, zipfile, warnings
CLI=pathlib.Path(__file__).with_name("guide_qa.py").resolve()
TEMPLATE=pathlib.Path(os.environ["NEXUS_GUIDE_TEMPLATE"]).resolve()
class GuideTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)
        self.good=TEMPLATE.read_bytes()
        self.put("good.html",self.good)
    def tearDown(self):self.temp.cleanup()
    def put(self,n,b): (self.root/n).write_bytes(b)
    def runcli(self,kind,name,status="STATIC_INSPECTED",code=0):
        r=subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(CLI),
            "--workspace",str(self.root),kind,name],capture_output=True,timeout=10)
        self.assertEqual(r.returncode,code,r.stderr)
        d=json.loads(r.stdout);self.assertEqual(d["status"],status)
        self.assertEqual(d["rendering"],"NOT_EXECUTED")
        self.assertEqual(d["offline_runtime"],"NOT_CERTIFIED")
        return d.get("result")
    def package(self,entries,method=zipfile.ZIP_DEFLATED):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(self.root/"x.zip","w",method) as z:
                for n,b in entries:z.writestr(n,b)
    def test_exact_template(self):
        r=self.runcli("html","good.html")
        self.assertEqual(r["sha256"],"2db170a3fd000a0cf825025773772dbcc94c63985b31a10d2960b91bca701ba7")
        self.assertEqual((r["action_cards"],r["action_groups"]),(6,2))
        self.assertEqual(r["gesture_structure"],"MARKERS_PRESENT")
        self.assertEqual(r["resource_indicators"],"NO_DETECTED_INDICATORS")
    def test_two_guides(self):
        self.package([("a.html",self.good),("b.html",self.good)])
        r=self.runcli("zip","x.zip");self.assertEqual((r["guide_count"],r["crc"]),(2,"VERIFIED"))
    def test_bad_name(self):
        self.package([("../a.html",self.good)]);self.runcli("zip","x.zip","REJECTED",2)
    def test_not_html(self):
        self.package([("a.html",self.good),("extra.css",b"a")]);self.runcli("zip","x.zip","REJECTED",2)
    def test_case_collision(self):
        self.package([("A.html",self.good),("a.HTML",self.good)]);self.runcli("zip","x.zip","REJECTED",2)
    def test_duplicate(self):
        self.package([("a.html",self.good),("a.html",self.good)]);self.runcli("zip","x.zip","REJECTED",2)
    def test_symlink_member(self):
        z=zipfile.ZipInfo("a.html");z.create_system=3;z.external_attr=(stat.S_IFLNK|0o777)<<16
        self.package([(z,b"other")]);self.runcli("zip","x.zip","REJECTED",2)
    def test_excess_members(self):
        self.package([(f"{i}.html",self.good) for i in range(17)]);self.runcli("zip","x.zip","REJECTED",2)
    def test_crc(self):
        self.package([("a.html",self.good)],zipfile.ZIP_STORED)
        f=self.root/"x.zip";b=bytearray(f.read_bytes());at=b.index(self.good);b[at+10]^=1;f.write_bytes(b)
        self.runcli("zip","x.zip","REJECTED",2)
    def test_no_title(self):
        self.put("bad.html",b"<html><body>x</body></html>");self.runcli("html","bad.html","REJECTED",2)
    def test_unknown_gesture(self):
        self.put("bad.html",self.good.replace(b'data-gesture="PRESS"',b'data-gesture="UNKNOWN"'))
        r=self.runcli("html","bad.html");self.assertEqual(r["gesture_structure"],"REVIEW_REQUIRED")
    def test_missing_icon(self):
        self.put("bad.html",self.good.replace(b'class="lg-icon"',b'class="wrong-icon"'))
        r=self.runcli("html","bad.html");self.assertGreater(r["cards_missing_icon_control_or_detail"],0)
    def test_duplicate_anchor(self):
        self.put("bad.html",self.good.replace(b"</body>",b'<div id="leyenda-gestos"></div></body>'))
        r=self.runcli("html","bad.html");self.assertEqual(r["duplicate_id_count"],1)
    def test_missing_anchor(self):
        self.put("bad.html",self.good.replace(b"</body>",b'<a href="#missing">link</a></body>'))
        r=self.runcli("html","bad.html");self.assertEqual(r["missing_fragment_count"],1)
    def test_css_and_script(self):
        self.put("bad.html",self.good.replace(b"</body>",b'<img src="local.png"><img srcset="other.png 2x"><style>@import "x.css";a{background:url(y.png)}</style><script>doNotExecute()</script></body>'))
        r=self.runcli("html","bad.html");self.assertEqual(r["resource_indicators"],"REVIEW_REQUIRED")
        self.assertEqual((r["nonembedded_resource_references"],r["css_import_indicators"],r["srcset_manual_review"],r["script_tags"]),(2,1,1,1))
    def test_citation_not_dependency(self):
        self.put("bad.html",self.good.replace(b"</body>",b'<a href="https://example.invalid/a">source</a></body>'))
        r=self.runcli("html","bad.html");self.assertEqual(r["nonfragment_navigation_links"],1)
        self.assertEqual(r["resource_indicators"],"NO_DETECTED_INDICATORS")
    def test_depth_limit(self):
        self.put("bad.html",b"<html><title>x</title>"+b"<div>"*260)
        self.runcli("html","bad.html","REJECTED",2)
    def test_readonly(self):
        f=self.root/"good.html";before=(f.stat().st_mtime_ns,hashlib.sha256(f.read_bytes()).digest())
        self.runcli("html","good.html")
        self.assertEqual(before,(f.stat().st_mtime_ns,hashlib.sha256(f.read_bytes()).digest()))
    def test_no_outside(self):self.runcli("html","../good.html","REJECTED",2)
    def test_no_symlink(self):
        (self.root/"link.html").symlink_to("good.html");self.runcli("html","link.html","REJECTED",2)
if __name__=="__main__":unittest.main()
