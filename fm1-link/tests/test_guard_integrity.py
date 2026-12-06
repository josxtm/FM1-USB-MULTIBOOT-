import json
import threading
import unittest
from unittest.mock import Mock,patch
from network import ap_lifecycle as ap
from setup_boot import supervise_guard

ID="3e2d49b9-b2e1-4adf-9f31-1d3eb6499e73"
def table(packets=0,verdict="drop"):
    return {"nftables":[{"metainfo":{"version":"1"}},
        {"table":{"family":"inet","name":ap.TABLE,"handle":1}},
        {"chain":{"family":"inet","table":ap.TABLE,"name":"input","hook":"input","prio":-10,"policy":"accept","handle":2}},
        {"rule":{"family":"inet","table":ap.TABLE,"chain":"input","handle":3,
                 "expr":[{"counter":{"packets":packets,"bytes":packets*60}},{verdict:None}]}}]}

class GuardTests(unittest.TestCase):
    def fingerprint(self,data):
        return ap.guard_fingerprint(lambda *_:json.dumps(data))
    def test_counters_do_not_change_digest(self):
        self.assertEqual(self.fingerprint(table()),self.fingerprint(table(12)))
    def test_verdict_changes_digest(self):
        self.assertNotEqual(self.fingerprint(table()),self.fingerprint(table(verdict="accept")))
    def test_rule_order_changes_digest(self):
        a=table();a["nftables"].append({"rule":{"expr":[{"accept":None}],"chain":"input"}})
        b=table();b["nftables"].append({"rule":{"expr":[{"accept":None}],"chain":"input"}})
        b["nftables"][-2:]=b["nftables"][-2:][::-1]
        self.assertNotEqual(self.fingerprint(a),self.fingerprint(b))
    def test_missing_table_rejected(self):
        with self.assertRaises(RuntimeError):self.fingerprint({"nftables":[]})
    def test_verify_detects_change(self):
        with patch.object(ap,"verify_live"),patch.object(ap,"guard_fingerprint",return_value="changed"):
            with self.assertRaisesRegex(RuntimeError,"changed"):ap.verify_guard(Mock(),ID,"expected")
    def test_watch_normal_stop(self):
        stop=Mock();stop.is_set.return_value=False;stop.wait.side_effect=[False,True]
        notify=Mock()
        with patch.object(ap,"verify_guard") as verify,patch.object(ap,"locked") as down,patch.object(ap,"contain") as contain:
            supervise_guard(ID,"expected",stop,Mock(),Mock(),notify)
            self.assertEqual(verify.call_count,2);notify.assert_called_once()
            down.assert_called_once();contain.assert_not_called()
    def test_watch_fault_no_delete(self):
        stop=Mock();stop.is_set.return_value=False;stop.wait.return_value=False
        notify=Mock();cmd=Mock()
        with patch.object(ap,"verify_guard",side_effect=[None,RuntimeError("changed")]),patch.object(ap,"locked") as down,patch.object(ap,"contain") as contain:
            with self.assertRaisesRegex(RuntimeError,"changed"):
                supervise_guard(ID,"expected",stop,Mock(),cmd,notify)
            notify.assert_called_once();contain.assert_called_once_with(cmd,ID);down.assert_not_called()
    def test_initial_failure_never_ready(self):
        notify=Mock()
        with patch.object(ap,"verify_guard",side_effect=RuntimeError("missing")),patch.object(ap,"contain") as contain:
            with self.assertRaises(RuntimeError):supervise_guard(ID,"expected",threading.Event(),Mock(),Mock(),notify)
            notify.assert_not_called();contain.assert_called_once()
    def test_containment_never_deactivates_other_uuid(self):
        cmd=Mock()
        with patch.object(ap,"active_uuid",return_value="other"):
            ap.contain(cmd,ID)
        cmd.assert_not_called()
    def test_pre_stopped_clean_shutdown(self):
        stop=threading.Event();stop.set()
        notify=Mock()
        with patch.object(ap,"verify_guard") as verify,patch.object(ap,"locked") as down:
            supervise_guard(ID,"expected",stop,Mock(),Mock(),notify)
            verify.assert_not_called();notify.assert_not_called();down.assert_called_once()

if __name__=="__main__":unittest.main()
