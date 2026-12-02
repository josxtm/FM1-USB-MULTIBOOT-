import unittest
from rotation_evidence import display_rotation


class RotationEvidenceTest(unittest.TestCase):
    def test_requested_rotation_is_not_actual(self):
        dump = """  Display: mDisplayId=0 (organized)
  DisplayRotation
    mRotation=0 mDeferredRotationPauseCount=0
    mUserRotationMode=USER_ROTATION_FREE mUserRotation=ROTATION_90
"""
        self.assertEqual(display_rotation(dump), 0)

    def test_landscape_actual(self):
        self.assertEqual(display_rotation("  Display: mDisplayId=0 (organized)\n    mRotation=1 mDeferredRotationPauseCount=0\n"), 1)

    def test_other_displays_and_missing_actual(self):
        dump = "  Display: mDisplayId=0\n    mUserRotation=ROTATION_90\n  Display: mDisplayId=1\n    mRotation=1\n"
        self.assertIsNone(display_rotation(dump))
        self.assertIsNone(display_rotation("mRotation=1"))
        self.assertIsNone(display_rotation("  Display: mDisplayId=0\n    mRotation=9\n"))

    def test_default_display_after_external(self):
        dump = "  Display: mDisplayId=2\n    mRotation=1\n  Display: mDisplayId=0\n    mRotation=0\n"
        self.assertEqual(display_rotation(dump), 0)
