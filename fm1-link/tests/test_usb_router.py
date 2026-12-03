import unittest
from unittest.mock import Mock
from pathlib import Path
from tempfile import TemporaryDirectory
from usb_router import validate_config, resolve, parse_listing, usb_identity, plan, reconcile

def fixture():
    cfg = {role: dict(slot=slot, vid="1234", pid="abcd", port="MIDI 1")
           for role, slot in zip(("minilab","fm1_a","fm1_b"), ("1-1.1","1-1.2","1-1.3"))}
    devices = {ep: dict(cfg[role], generation=str(i))
               for i, (role, ep) in enumerate(zip(cfg, ("20:0","24:0","28:0")))}
    return cfg, devices

def snap(devices, edges=(), sources=None, sinks=None):
    return devices, set(edges), set(devices if sources is None else sources), set(devices if sinks is None else sinks)

class USBRouterTests(unittest.TestCase):
    def test_listing(self):
        text = "client 20: 'Keys' [type=kernel,card=1]\n    0 'MIDI 1'\n        Connecting To: 24:0, 28:0\nclient 24: 'FM1' [type=kernel,card=2]\n    0 'MIDI 1'\n        Connected From: 20:0\n"
        ports, edges = parse_listing(text)
        self.assertEqual(ports["20:0"], (1,"MIDI 1"))
        self.assertEqual(edges, {("20:0","24:0"),("20:0","28:0")})
    def test_sysfs_identity(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            usb = root / "1-1.2"
            interface = usb / "1-1.2:1.0"
            interface.mkdir(parents=True)
            for k,v in (("idVendor","1234"),("idProduct","abcd"),("devnum","7")):
                (usb/k).write_text(v)
            (root/"card2").mkdir()
            (root/"card2"/"device").symlink_to(interface)
            self.assertEqual(usb_identity(2, root), ("1-1.2","1234","abcd","7"))
            self.assertIsNone(usb_identity(3, root))
    def test_identical_devices_and_renumbering(self):
        cfg, devices = fixture()
        devices["32:0"] = devices.pop("24:0")
        self.assertEqual(resolve(validate_config(cfg), devices),
                         {"minilab":"20:0","fm1_a":"32:0","fm1_b":"28:0"})
    def test_duplicate_slot_rejected(self):
        cfg, devices = fixture()
        cfg["fm1_b"]["slot"] = cfg["fm1_a"]["slot"]
        with self.assertRaises(ValueError):
            validate_config(cfg)
    def test_ambiguity_rejected(self):
        cfg, devices = fixture()
        devices["25:0"] = dict(devices["24:0"])
        with self.assertRaises(ValueError):
            resolve(cfg, devices)
    def test_wrong_pid_and_missing_device(self):
        cfg, devices = fixture()
        devices["24:0"]["pid"] = "0000"
        self.assertEqual(plan(cfg,snap(devices))[1], {("20:0","28:0")})
    def test_wrong_direction(self):
        cfg, devices = fixture()
        with self.assertRaises(ValueError):
            plan(cfg,snap(devices,sinks={"28:0"}))
    def test_external_route_refused(self):
        cfg, devices = fixture()
        with self.assertRaises(ValueError):
            plan(cfg,snap(devices, [("28:0","20:0")]))
    def test_other_port_external_route_refused(self):
        cfg, devices = fixture()
        devices["20:1"] = dict(devices["20:0"], port="DAW")
        with self.assertRaises(ValueError):
            plan(cfg,snap(devices, [("20:1","99:0")]))
    def test_idempotent(self):
        cfg, devices = fixture()
        connect = Mock()
        result = reconcile(cfg, lambda:snap(devices,[("20:0","24:0"),("20:0","28:0")]),connect)
        self.assertEqual(result["added"], [])
        connect.assert_not_called()
    def test_reconnect(self):
        cfg, devices = fixture()
        devices["32:0"] = dict(devices.pop("24:0"),generation="10")
        connect = Mock()
        result = reconcile(cfg, lambda:snap(devices,[("20:0","28:0")]),connect)
        connect.assert_called_once_with("20:0","32:0")
        self.assertEqual(result["added"], [("20:0","32:0")])
    def test_race_generation_change(self):
        cfg, devices = fixture()
        changed = dict(devices, **{"24:0":dict(devices["24:0"],generation="99")})
        connect = Mock()
        with self.assertRaises(ValueError):
            reconcile(cfg, Mock(side_effect=[snap(devices),snap(changed)]),connect)
        connect.assert_not_called()
    def test_unknown_connection_format_rejected(self):
        with self.assertRaises(ValueError):
            parse_listing("client 20: 'X' [type=kernel,card=1]\n    0 'MIDI'\n        Connecting To: broken\n")

if __name__ == "__main__":
    unittest.main()
