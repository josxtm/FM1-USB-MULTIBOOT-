import copy
import json
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch
import unittest

import auto_resolved as ar


class SelectiveOrders(unittest.TestCase):
    def setUp(self):
        self.destinations = ["practice", "wifi", "knowledge-radar", "analyzer"]
        self.edges = {f"orders:{n}:order": {} for n in self.destinations}
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for key in ("AR-CHECK-002", ar.PILOT):
                filename = key + ".json"
                (directory / filename).write_bytes((ar.ORDERS / filename).read_bytes())
            self.orders = ar.load_orders(directory, self.edges)
        self.order = self.orders["AR-CHECK-002"]
        self.event = {"id": "002-r", "order_id": self.order["id"], "state": "received",
                      "timestamp": "2026-11-30T04:00:00Z", "edge_id": "orders:wifi:order",
                      "order_blob": self.order["blob"], "evidence": "lectura documentada"}

    def snapshot(self, entries, node="wifi"):
        return ar.report(self.orders, self.edges, [(node, entries, False)], "a" * 40)

    def test_pilot_exclusive_and_absence_is_pending(self):
        for node, orders in self.snapshot([])["inboxes"].items():
            self.assertEqual(node == "analyzer", any(o["id"] == ar.PILOT for o in orders))
            self.assertTrue(all(o["state"] == "pending" for o in orders))
        self.assertEqual(self.snapshot([])["packets"], [])

    def test_retry_resumes_and_only_closes_one_recipient(self):
        blocked = dict(self.event, id="002-b", state="blocked")
        retry = dict(self.event, id="002-r2")
        final = dict(self.event, id="002-c", state="completed", reference="a" * 40)
        data = self.snapshot([self.event, blocked, retry, final])
        self.assertEqual("completed", data["inboxes"]["wifi"][0]["state"])
        self.assertEqual("pending", data["inboxes"]["practice"][0]["state"])
        self.assertEqual([e["id"] for e in data["packets"]], ["002-r","002-b","002-r2","002-c"])

    def test_reject_bad_receipts(self):
        final = dict(self.event, id="002-c", state="completed", reference="f" * 40)
        invalid = [[final], [self.event, self.event], [self.event, final, self.event],
                   [dict(self.event, edge_id="orders:practice:order")],
                   [dict(self.event, order_blob="a" * 40)],
                   [dict(self.event, timestamp="2026-11-30T01:00:00")],
                   [self.event, dict(final, timestamp="2026-11-29T01:00:00Z")],
                   [self.event, dict(final, evidence="")]]
        for events in invalid:
            with self.subTest(events=events), self.assertRaises(ValueError):
                self.snapshot(events)
        with self.assertRaises(ValueError):
            self.snapshot([self.event], node="screen")

    def test_reject_wildcards_and_unknown_action(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "NEW.json"
            for changed in ({"targets": ["*"]}, {"targets": []}, {"targets": ["agenda"]},
                            {"targets": ["screen"]}, {"action": "run-command"}):
                path.write_text(json.dumps(dict(self.order, id="NEW", **changed)))
                with self.subTest(changed=changed), self.assertRaises(ValueError):
                    ar.load_orders(path.parent, self.edges)

    def test_transfer_attributed_to_observing_endpoint(self):
        edge = {"id":"analyzer:screen:compatibility", "source":"analyzer", "target":"screen",
                "kind":"compatibility"}
        event = {"id":"p1", "packet_id":"profile-1", "edge_id":edge["id"], "state":"sent",
                 "timestamp":"2026-11-30T00:00:00Z", "reference":"c" * 40, "evidence":"perfil publicado"}
        edges = {edge["id"]:edge}
        nodes = {"analyzer":{}, "screen":{}}
        self.assertEqual("sent", ar.observe_transfers("analyzer", [event], edges, nodes)[0]["state"])
        with self.assertRaises(ValueError):
            ar.observe_transfers("analyzer", [dict(event, state="received")], edges, nodes)

    def test_duplicate_and_inconsistent_edges(self):
        edge = {"id":"orders:wifi:order", "source":"orders", "target":"wifi", "kind":"order"}
        topology = {"schema":1, "nodes":[{"id":"orders"},{"id":"wifi"}], "edges":[edge]}
        self.assertEqual([edge["id"]], list(ar.routes(topology)))
        duplicated = copy.deepcopy(topology)
        duplicated["edges"].append(edge)
        for bad in (duplicated, dict(topology, edges=[dict(edge, target="screen")])):
            with self.assertRaises(ValueError):
                ar.routes(bad)

    def test_nested_checkout_reads_one_consistent_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            kb = root / "fm1-practice/knowledge-base"
            kb.mkdir(parents=True)
            directory = kb / "orders"
            directory.mkdir()
            name = self.order["id"] + ".json"
            (directory / name).write_bytes((ar.ORDERS / name).read_bytes())
            data = root / "dashboard/data"
            (data / "status").mkdir(parents=True)
            topology = {"schema": 1, "nodes": [{"id": n} for n in ["orders", *self.destinations]],
                        "edges": [{"id": e, "source": "orders", "target": e.split(":")[1],
                                   "kind": "order"} for e in self.edges]}
            raw = json.dumps(topology).encode()
            (data / "god-mode-topology.json").write_bytes(raw)
            final = dict(self.event, id="002-c", state="completed", reference=ar.blob_id(raw))
            status = {"schema": 1, "key": "wifi", "auto_resolved_events": [self.event, final]}
            (data / "status/wifi.json").write_text(json.dumps(status))
            (data / "status/practice.json").write_text("{")
            subprocess.run(["git", "init", "-q", tmp], check=True)
            subprocess.run(["git", "-C", tmp, "add", "."], check=True)
            subprocess.run(["git", "-C", tmp, "-c", "user.name=Test", "-c", "user.email=test@invalid",
                            "commit", "-qm", "fixture"], check=True)
            with patch.object(ar, "KB", kb):
                view = ar.observe("HEAD", directory, node_filter="wifi")
                self.assertEqual("completed", view["inboxes"]["wifi"][0]["state"])
                self.assertEqual(2, len(view["packets"]))
                with self.assertRaises(ValueError):
                    ar.observe("HEAD", directory)

            (data / "god-mode-topology.json").write_text(json.dumps(dict(topology, revision=2)))
            commit = ["git", "-C", tmp, "-c", "user.name=Test", "-c", "user.email=test@invalid",
                      "commit", "-qam", "migrate topology"]
            subprocess.run(commit, check=True)
            with patch.object(ar, "KB", kb):
                self.assertEqual(2, len(ar.observe("HEAD", directory, node_filter="wifi")["packets"]))
            rogue = subprocess.check_output(["git", "-C", tmp, "hash-object", "-w", "--stdin"],
                                            input=json.dumps(dict(topology, revision=3)).encode()).decode().strip()
            final["reference"] = rogue
            (data / "status/wifi.json").write_text(json.dumps(status))
            subprocess.run(commit, check=True)
            with patch.object(ar, "KB", kb), self.assertRaisesRegex(ValueError, "not a published topology"):
                ar.observe("HEAD", directory, node_filter="wifi")

    def test_resume_existing_task_blocks_foreign_closed_and_unmet_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for name in ("tasks", "requests"):
                (base / name).mkdir()
            task = {"task_id": "t", "request_id": "r", "project": "wifi", "status": "pending"}
            (base / "tasks/t.json").write_text(json.dumps(task))
            request = {"request_id": "r", "dependencies": ["d"], "module": "connectivity.wifi",
                       "status": "in_progress"}
            (base / "requests/r.json").write_text(json.dumps(request))
            for state, expected in [("pending", "waiting_dependencies"), ("closed", "eligible")]:
                (base / "requests/d.json").write_text(json.dumps({"request_id": "d", "status": state}))
                self.assertEqual(expected, ar.task_context("t", "wifi", base)["eligibility"])
            self.assertEqual("reassigned", ar.task_context("t", "practice", base)["eligibility"])
            (base / "tasks/t.json").write_text(json.dumps(dict(task, status="done")))
            self.assertEqual("inactive", ar.task_context("t", "wifi", base)["eligibility"])
            with self.assertRaises(ValueError):
                ar.task_context("../t", "wifi", base)

    def test_observed_colon_separated_ids_stay_distinct(self):
        received = dict(self.event, id="AR-CHECK-002:wifi:received:1")
        closed = dict(self.event, id="AR-CHECK-002:wifi:completed:1",
                      state="completed", reference="a" * 40)
        self.assertEqual("completed", self.snapshot([received, closed])["inboxes"]["wifi"][0]["state"])
        with self.assertRaisesRegex(ValueError, "repeated event ID"):
            self.snapshot([received, received])
        for bad in ["", "x y", "a" * 97, "x\ny"]:
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "invalid event ID"):
                self.snapshot([dict(received, id=bad)])
