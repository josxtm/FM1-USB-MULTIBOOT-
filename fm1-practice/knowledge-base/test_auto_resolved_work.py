import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import auto_resolved as ar
import auto_resolved_proof as proof


class VerifiedWork(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.kb = self.root / proof.ROOT
        self.orders = self.kb / "auto-resolved/orders"
        self.orders.mkdir(parents=True)
        self.key = "choa-d6005e406932fd7cbcb1483b"
        self.node = "knowledge-radar"
        self.file = self.kb / "auto-resolved/accepted" / (self.key + ".json")
        self.git("init", "-q")
        self.git("config", "user.name", "Tests")
        self.git("config", "user.email", "test@invalid")
        self.file.parent.mkdir(parents=True)
        shutil.copyfile(ar.KB / "auto-resolved/accepted" / self.file.name, self.file)
        a = proof.read(self.file)
        seal = proof.seal_path(self.kb, a["seal"])
        seal.parent.mkdir()
        shutil.copyfile(proof.seal_path(ar.KB, a["seal"]), seal)
        self.seal = proof.load_seal(self.kb, a["seal"])
        for folder, key in [("tasks", self.key), ("requests", a["request_id"])]:
            path = Path("coordination") / folder / (key + ".json")
            row = proof.read(ar.KB / path)
            row["status"] = "pending"
            self.put(self.kb / path, row)
        a["result"] = {"path": "batches/work.json", "equals": {"/conclusion": "verified"}}
        self.put(self.file, a)
        edges = ["orders:knowledge-radar:order", "orders:practice:order", "kb:practice:index"]
        self.edges = {e: dict(zip(("source","target","kind"),e.split(":")),id=e) for e in edges}
        topo = {"schema":1,"nodes":[{"id":n} for n in ("orders",self.node,"practice","kb")],
                "edges":list(self.edges.values())}
        self.put(self.root / ar.DATA / "god-mode-topology.json", topo)
        self.commit("dispatch")
        patcher = patch.object(ar, "KB", self.kb)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.review, self.work = self.view()["inboxes"][self.node]

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args]).decode().strip()

    def commit(self, msg):
        self.git("add", ".")
        self.git("commit", "-qm", msg)
        return self.git("rev-parse","HEAD")

    def put(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def view(self):
        return ar.observe("HEAD", self.orders)

    def test_only_accepted_and_unambiguous_tasks_dispatch_once(self):
        self.assertEqual(self.review["action"], "review-handoff")
        self.assertEqual(self.work["next_action"], "await_review")
        self.assertEqual(self.work["blob"], self.view()["inboxes"][self.node][1]["blob"])
        proof.admit_assignment(self.kb, self.file, ar.task_context)
        record = proof.read(self.file)
        record["node"] = "practice"
        self.put(self.file, record)
        with self.assertRaises(ValueError):
            proof.admit_assignment(self.kb, self.file, ar.task_context)
        record["request_id"] = "ambiguous"
        self.put(self.file, record)
        with self.assertRaises(ValueError):
            self.view()
        self.file.unlink()
        self.assertEqual(self.view()["inboxes"], {})

    def test_review_bound_to_real_finding_run_and_commit(self):
        event = {"reference":self.seal["source_commit"],"finding_id":self.key,"run_id":self.seal["run_id"]}
        proof.validate_review(self.kb, self.review, event)
        for key, wrong in [("reference","0"*40),("finding_id","wrong"),("run_id",1)]:
            with self.assertRaises(ValueError):
                proof.validate_review(self.kb,self.review,dict(event, **{key:wrong}))

    def test_recover_after_effect_before_receipt_and_pair_packet(self):
        def event(order, stage, **fields):
            return dict(id=order["id"]+"-"+stage, state=stage, order_id=order["id"], order_blob=order["blob"],
                        edge_id="orders:knowledge-radar:order", timestamp="2090-01-01T00:00:00Z",
                        evidence="fixture", **fields)
        feed = [event(self.review,"received"), event(self.review,"completed", reference=self.seal["source_commit"],
                finding_id=self.key,run_id=self.seal["run_id"]),event(self.work,"received")]
        status = self.root / ar.DATA / "status/knowledge-radar.json"
        def save():
            self.put(status,{"schema":1,"key":self.node,"auto_resolved_events":feed})
            self.commit("status")
        save()
        work = self.work
        bound = {k:work[k] for k in ("task_id","request_id","finding_id")}
        path = self.kb / "batches/work.json"
        payload = {"auto_resolved":dict(bound,order_id=work["id"],order_blob=work["blob"],node=self.node),
                   "conclusion":"verified"}
        self.put(path,payload)
        effect = self.commit("publish work")
        snapshot = self.view()
        self.assertEqual("recover_receipt",snapshot["inboxes"][self.node][1]["next_action"])
        self.assertEqual(snapshot,self.view())
        delivery = snapshot["deliveries"][0]
        self.assertEqual(effect,delivery["reference"])
        feed.append(event(work,"completed",reference=effect,result_blob=delivery["result_blob"]))
        save()
        self.assertEqual("closed",self.view()["inboxes"][self.node][1]["next_action"])
        receipt = dict(delivery, id="ack",state="received",timestamp="2090-01-01T00:00:00Z")
        p = self.root / ar.DATA / "status/practice.json"
        self.put(p,{"schema":1,"key":"practice","auto_resolved_packets":[receipt]})
        self.commit("read delivery")
        self.assertTrue(self.view()["deliveries"][0]["received"])
        self.put(p,{"schema":1,"key":"practice","auto_resolved_packets":[dict(receipt,reference="a"*40)]})
        self.commit("wrong receipt")
        with self.assertRaisesRegex(ValueError,"delivery acknowledgement"):
            self.view()
        self.put(p,{"schema":1,"key":"practice"})
        self.put(path,dict(payload,conclusion="mutated"))
        self.commit("overwritten result")
        with self.assertRaisesRegex(ValueError,"rewritten"):
            self.view()

    def test_forged_initial_result(self):
        proof.check_spec(self.work["result"])
        self.put(self.kb / "batches/work.json",{"auto_resolved":{"node":"wifi"}})
        self.commit("foreign effect")
        with self.assertRaisesRegex(ValueError,"another order"):
            self.view()

    def test_values_are_typed_and_paths_are_restricted(self):
        for path in ["../secret.json","/tmp/work.json","auto-resolved/orders/foo.json"]:
            with self.assertRaises(ValueError):
                proof.check_spec({"path":path,"equals":{"/value":True}})
        self.assertNotEqual(proof.canonical(True),proof.canonical(1))
        self.assertEqual("yes",proof.value_at({"a/b":[{"x~y":"yes"}]},"/a~1b/0/x~0y"))
