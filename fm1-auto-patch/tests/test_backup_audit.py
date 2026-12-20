import unittest
from dataclasses import replace
from core.backup_audit import Observation, BackupRecord, audit_backup, digest

DATA = b"synthetic snapshot; not a firmware"
OBS = Observation("fixture-A", "ABC123", len(DATA), 0, 9, digest(DATA[:9]))
REC = BackupRecord("fixture-A", "ABC123", digest(DATA))


class BackupAuditTests(unittest.TestCase):
    def test_consistent_fixture(self):
        self.assertEqual(audit_backup(OBS, REC, DATA, DATA), ())

    def test_wrong_unit_same_chip(self):
        self.assertIn("cross_unit", audit_backup(OBS, replace(REC, unit_ref="fixture-B"), DATA, DATA))

    def test_empty_identity(self):
        self.assertIn("identity_unknown", audit_backup(replace(OBS, unit_ref=""), replace(REC, unit_ref=""), DATA, DATA))

    def test_unknown_chip(self):
        self.assertIn("chip_unknown", audit_backup(replace(OBS, chip="OLD"), replace(REC, chip="OLD"), DATA, DATA))

    def test_chip_mismatch(self):
        self.assertIn("chip_mismatch", audit_backup(OBS, replace(REC, chip="DEF456"), DATA, DATA))

    def test_partial_read(self):
        self.assertIn("incomplete_read", audit_backup(OBS, REC, DATA[:-1], DATA))

    def test_reads_differ(self):
        self.assertIn("reads_differ", audit_backup(OBS, REC, DATA, DATA[:-1] + b"!"))

    def test_corrupted_digest(self):
        self.assertIn("backup_digest_mismatch", audit_backup(OBS, replace(REC, digest="0" * 64), DATA, DATA))

    def test_factory_mismatch(self):
        self.assertIn("factory_digest_mismatch", audit_backup(replace(OBS, factory_digest="0" * 64), REC, DATA, DATA))

    def test_factory_missing(self):
        self.assertIn("factory_evidence_missing", audit_backup(replace(OBS, factory_digest=""), REC, DATA, DATA))

    def test_factory_blank(self):
        for value in (0, 255):
            data = bytes([value]) * 9 + DATA[9:]
            self.assertIn("factory_evidence_ambiguous", audit_backup(replace(OBS, factory_digest=digest(data[:9])), replace(REC, digest=digest(data)), data, data))

    def test_factory_range(self):
        for start, end in ((-1, 9), (9, 9), (0, len(DATA)+1), (False, 9)):
            self.assertIn("factory_range_invalid", audit_backup(replace(OBS, factory_start=start, factory_end=end), REC, DATA, DATA))

    def test_invalid_capacity(self):
        for cap in (0, -1, True, 2**30):
            self.assertIn("capacity_invalid", audit_backup(replace(OBS, capacity=cap), REC, DATA, DATA))

    def test_nonbytes(self):
        self.assertIn("invalid_read_type", audit_backup(OBS, REC, bytearray(DATA), DATA))
