import json,os,pathlib,shutil,subprocess,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
FIX=pathlib.Path(os.environ["NEXUS_QA_ROOT"]).resolve()
class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.work=pathlib.Path(self.temp.name)
        for f in (FIX/"catalog").glob("*.json"):shutil.copyfile(f,self.work/f.name)
        self.u=json.loads((self.work/"FM1-UNIVERSE.json").read_text())
        self.p=json.loads((self.work/"PROJECTS.json").read_text())
    def tearDown(self):self.temp.cleanup()
    def call(self,*args,code=0,status=None):
        r=subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(ROOT/"nexusctl.py"),*args],
             capture_output=True,timeout=45)
        self.assertEqual(r.returncode,code,r.stderr)
        d=json.loads(r.stdout)
        if status:self.assertEqual(d["status"],status)
        return d
    def cat(self,*a,code=0,status="SNAPSHOT_MATCHED"):
        d=self.call("catalog","--workspace",str(self.work),*a,code=code,status=status)
        self.assertEqual(d["authority"],"DESCRIPTIVE_ONLY")
        self.assertEqual(d["live_status"],"UNKNOWN")
        self.assertEqual(d["execution_permission"],"NOT_GRANTED")
        return d.get("result")
    def test_summary(self):
        r=self.cat("summary")
        self.assertEqual((r["node_count"],r["project_count"],r["edge_count"]),(37,26,87))
        self.assertEqual(r["edges_transport_verified"],0)
        self.assertFalse(r["verified_current_schedule"])
    def test_all_nodes(self):
        r=self.cat("nodes")["nodes"]
        self.assertEqual([x["id"] for x in r],[x["id"] for x in self.u["nodes"]])
        projects={x["id"]:x for x in self.p["projects"]}
        for x,y in zip(r,self.u["nodes"]):
            self.assertEqual(x["scope"],y["scope"])
            self.assertEqual(x["project"],projects.get(y["project_id"]))
            self.assertEqual(x["runtime_status"],"UNKNOWN")
    def test_all_connections(self):
        # One CLI query per node, compare exact union and endpoints to original topology.
        found={}
        for node in self.u["nodes"]:
            k=node["id"]
            r=self.cat("connections",k)["connections"]
            e=[x for x in self.u["edges"] if k in (x["source"],x["target"])]
            self.assertEqual(r,e)
            for x in r:found[x["id"]]=x
        self.assertEqual(found,{x["id"]:x for x in self.u["edges"]})
    def test_excluded_manager(self):
        x=self.cat("node","manager")["node"]
        self.assertIn("excluido",x["scope"]);self.assertIn("no incorporar",x["auto_resolved_reference"])
    def test_paused_multiboot(self):
        x=self.cat("node","multiboot")["node"]
        self.assertIn("aplazado",x["auto_resolved_reference"])
    def test_unknown_node(self):self.cat("node","nexus",code=2,status="REJECTED")
    def test_capability_scope(self):
        r=self.cat("capabilities")["proposed_adapters"]
        self.assertEqual(len(r),5)
        ids={n["id"] for n in self.u["nodes"]}
        self.assertTrue(all(set(x["related_nodes"])<=ids for x in r))
        self.assertTrue(all(x["live"] not in ("ACTIVE","GRANTED") for x in r))
    def test_changed_universe(self):
        p=self.work/"FM1-UNIVERSE.json";p.write_bytes(p.read_bytes()+b" ")
        self.cat("summary",code=3,status="BLOCKED")
    def test_missing_projects(self):
        (self.work/"PROJECTS.json").unlink();self.cat("summary",code=3,status="BLOCKED")
    def test_no_symlink(self):
        p=self.work/"PROJECTS.json";p.unlink();p.symlink_to(FIX/"catalog"/p.name)
        self.cat("summary",code=3,status="BLOCKED")
    def test_info(self):
        r=self.call("info");self.assertEqual(r["groups"],["core","history","guide","timing","catalog"])
    def test_reject_other_group(self):self.call("shell","ls",code=2,status="REJECTED")
    def test_core_route(self):self.call("core","emu","profiles",status="DECLARED_NOT_EXECUTED")
    def test_history_route(self):
        self.call("history","--workspace",str(FIX/"history"),"requests","public-request-results.json",status="HISTORICAL_SNAPSHOT_MATCHED")
    def test_guide_route(self):
        self.call("guide","--workspace",str(FIX/"guide"),"html","template.html",status="STATIC_INSPECTED")
    def test_timing_route(self):
        self.call("timing","--workspace",str(ROOT/"n4/evidence"),"--sources",str(FIX/"timing"),"scalar-fixture.json",status="SCALAR_DIAGNOSTIC_COMPLETE")
if __name__=="__main__":unittest.main()
