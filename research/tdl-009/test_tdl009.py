from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from concurrent.futures import ThreadPoolExecutor

import demo
import lab
from evidence import Journal, digest, encode


class Integration(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = Journal(self.root)
        self.inputs = demo.case()
        self.sim, self.reads, self.raw, self.meta = self.inputs
        self.project = demo.PROJECT

    def send(self, **kw):
        return lab.publish(self.root, "ack", self.project, *self.inputs, demo.freeze(self.inputs),
                           approved=True, **kw)

    def test_round_trip_old(self):
        h = self.send()
        p, proof, receipt = lab.recover(self.root, "ack")
        self.assertEqual((p, proof["profile"], receipt), (demo.PROJECT, "OLD", h))
        self.assertFalse(proof["write_authorized"])
        self.assertNotIn(demo.UID, self.db.path.read_text())

    def test_round_trip_new_and_jam(self):
        self.inputs = demo.case(0xB36014)
        self.send()
        p, proof, _ = lab.recover(self.root, "ack")
        self.assertEqual(proof["profile"], "NEW")
        self.assertEqual(lab.jam(p), ("b", [("on", 0, 60), ("off", 0, 60)], [("off", "b")]))

    def test_lost_ack_repeat(self):
        self.assertEqual(self.send(), self.send())
        self.assertEqual(len(self.db.read()), 1)

    def test_conflict(self):
        self.send()
        self.project = dict(demo.PROJECT, start="b")
        with self.assertRaisesRegex(ValueError, "conflict"):
            self.send()
        self.assertEqual(lab.recover(self.root, "ack")[0], demo.PROJECT)

    def test_disconnect(self):
        with self.assertRaises(ConnectionError):
            self.send(cut=True)
        self.assertEqual(self.db.read(), [])

    def test_interruption_preserves_old(self):
        h = self.db.commit("before", {"write_authorized": False})
        with self.assertRaises(InterruptedError):
            self.send(interrupt=True)
        self.assertEqual([x["hash"] for x in Journal(self.root).read()], [h])
        with self.assertRaises(KeyError):
            lab.recover(self.root, "ack")
        self.send()
        self.assertEqual(len(self.db.read()), 2)

    def test_hash_chain_tampered(self):
        self.send()
        self.db.path.write_bytes(self.db.path.read_bytes().replace(b"OLD", b"NEW"))
        with self.assertRaisesRegex(ValueError, "chain"):
            self.db.read()

    def test_chain_reordered(self):
        self.send()
        self.db.commit("after", {"write_authorized": False})
        self.db.path.write_bytes(encode(self.db.read()[::-1]))
        with self.assertRaisesRegex(ValueError, "chain"):
            self.db.read()

    def test_truncated(self):
        self.send()
        self.db.path.write_bytes(self.db.path.read_bytes()[:-2])
        with self.assertRaises(ValueError):
            self.send()

    def test_writers(self):
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda i: Journal(self.root).commit(str(i), {"write_authorized": False}), range(12)))
        self.assertEqual(len(self.db.read()), 12)

    def test_deny_authorization(self):
        with self.assertRaisesRegex(ValueError, "offline"):
            self.db.commit("offline", {"write_authorized": True})

    def test_project_swapped(self):
        self.send()
        f = next(self.root.glob("*/v-*.json"))
        f.write_bytes(lab.projects.pack({"ghost": 1}))
        with self.assertRaisesRegex(ValueError, "project hash"):
            lab.recover(self.root, "ack")

    def test_no_approval(self):
        with self.assertRaisesRegex(ValueError, "NO_EXPLICIT_APPROVAL"):
            lab.publish(self.root, "x", self.project, *self.inputs, demo.freeze(self.inputs))
        self.assertFalse(self.db.read())

    def test_fresh_valid_but_changed(self):
        sim = replace(self.sim, host=61)
        with self.assertRaisesRegex(ValueError, "stale review"):
            lab.review(sim, *self.inputs[1:], prior=demo.freeze(self.inputs), approved=True)

    def reject(self, why, sim=None, reads=None):
        with self.assertRaisesRegex(ValueError, why):
            lab.review(sim or self.sim, reads or self.reads, self.raw, self.meta, approved=True)
        self.assertFalse(self.db.read())

    def test_wrong_model_shared_new(self):
        self.sim, self.reads, _, _ = demo.case(0xB36014)
        self.reject("MODEL", replace(self.sim, normal=replace(self.sim.normal, model="SMK-37")))

    def test_stale_session(self):
        self.reject("SESSION", replace(self.sim, download=replace(self.sim.download, session="other")))

    def test_crossed_profiles(self):
        self.reject("divergence", reads=(self.reads[0], demo.record(0xB36014)))

    def test_wrong_uid(self):
        self.reject("UID", replace(self.sim, download=replace(self.sim.download, uid="a"*16)))

    def test_uid_placeholder(self):
        self.reject("UID", reads=(demo.record(0x856014, uid="0"*16),)*2)

    def test_unknown_jedec(self):
        self.reject("UNKNOWN", reads=(demo.record(0xEB6014),)*2)

    def test_incomplete_measurement(self):
        self.reject("identity", replace(self.sim, normal=replace(self.sim.normal, jedec=None)))

    def test_host_power(self):
        self.reject("HOST_POWER", replace(self.sim, host=29))

    def test_wrong_capacity(self):
        self.reject("CHIP", replace(self.sim, capacity=1048575))

    def test_forbidden_transition(self):
        self.reject("TRANSITION", replace(self.sim, transition=False))

    def test_incompatible_package(self):
        self.reject("INCOMPATIBLE", replace(self.sim, allowed_chips=frozenset([0xB36014])))

    def test_bad_crc(self):
        self.reject("CRC", reads=(self.reads[0], self.reads[1][:10]+b"Z"+self.reads[1][11:]))

    def test_real_smiley_strict(self):
        proof = lab.firmware(self.raw, self.meta)
        self.assertTrue(proof["strict_pass"])
        self.assertEqual(proof["physical_profile"], "UNKNOWN")

    def real_trim(self, index):
        raw, meta = demo.sample(index)
        with self.assertRaisesRegex(ValueError, "TRIMMED_PADDING"):
            lab.firmware(raw, meta)
        with self.assertRaisesRegex(lab.fwsc.ref.FM1Error, "stored length"):
            lab.fwsc.inspect(raw, meta)
        proof = lab.firmware(raw, meta, allow_trim=True)
        self.assertEqual((proof["trimmed"], proof["strict_pass"]), (26, False))

    def test_real_astra(self):
        self.real_trim(2)

    def test_real_kick(self):
        self.real_trim(0)

    def test_real_body_tamper(self):
        with self.assertRaisesRegex(ValueError, "ENTRY_CRC"):
            lab.firmware(self.raw[:2048]+bytes([self.raw[2048]^1])+self.raw[2049:], self.meta)

    def test_real_header_tamper(self):
        with self.assertRaisesRegex(ValueError, "HEADER_CRC"):
            lab.firmware(bytes([self.raw[0]^1])+self.raw[1:], self.meta)

    def test_crossed_catalog(self):
        with self.assertRaisesRegex(ValueError, "pin"):
            lab.firmware(self.raw, demo.sample(0)[1])
