import hashlib
import tempfile
import unittest
from pathlib import Path
from group_journal import Journal, Invalid
from staging import Stage

class Validation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.j = Journal(Path(self.tmp.name) / 'journal', bytes(2048), create=True)
    def stage(self, validator):
        s = Stage(self.j, validator)
        s.commit(s.token, [(1, b'X' * 512)])
        return s
    def test_explicit_approval(self):
        def approve(image, changes):
            self.assertIs(type(image), bytes)
            with self.assertRaises(TypeError): image[0] = 1
            return hashlib.sha256(image).hexdigest(), changes
        self.stage(approve).publish()
        self.assertEqual(bytes(self.j.image[512:1024]), b'X' * 512)
    def test_reject_absence_wrong_identity_and_exception(self):
        for validator in [None, lambda i,c: None, lambda i,c: ('0'*64,c), lambda i,c: (_ for _ in ()).throw(ValueError())]:
            with self.subTest(validator=validator):
                s = self.stage(validator)
                with self.assertRaises((Invalid,ValueError)): s.publish()
                self.assertEqual(bytes(self.j.image), bytes(2048))
    def test_reentrant_stage(self):
        def validate(image,changes):
            with self.assertRaises(Invalid): s.commit(s.token, [(0, b'A'*512)])
            return hashlib.sha256(image).hexdigest(), changes
        s = self.stage(validate)
        s.publish()
    def test_changed_journal_rejected(self):
        def validate(image,changes):
            self.j.image[0] = 1
            return hashlib.sha256(image).hexdigest(), changes
        with self.assertRaises(Invalid): self.stage(validate).publish()
        self.assertEqual(Journal(self.j.path,self.j.base).image,bytes(2048))

if __name__ == '__main__': unittest.main()
