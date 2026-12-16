import unittest
from dataclasses import replace
from core.gate import Evidence, blockers

class GateTests(unittest.TestCase):
    def setUp(self):
        self.ok = Evidence("synthetic-001", "OLD", "synthetic-001", True, True, True, True, True, True, True, True)
    def test_default_denied(self):
        self.assertTrue(blockers(Evidence("", "UNKNOWN", "")))
    def test_each_gate_required(self):
        for field in ("backup_verified", "recovery_verified", "exact_profile", "integrity_verified", "audio_validated", "physical_validated", "usb_exclusive", "user_confirmed"):
            with self.subTest(field=field):
                self.assertTrue(blockers(replace(self.ok, **{field: False})))
    def test_cross_device_denied(self):
        self.assertIn("backup_wrong_device", blockers(replace(self.ok, backup_device="synthetic-002")))
    def test_unknown_memory_denied(self):
        self.assertIn("memory_unknown", blockers(replace(self.ok, memory="UNKNOWN")))
    def test_complete_fixture(self):
        self.assertEqual(blockers(self.ok), ())
    def test_empty_identity_denied(self):
        self.assertIn("device_unknown", blockers(replace(self.ok, device="", backup_device="")))
