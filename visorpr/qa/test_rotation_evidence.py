import unittest
import struct
from rotation_evidence import display_rotation, screenshot_orientation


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


class ScreenshotOrientationTest(unittest.TestCase):
    @staticmethod
    def header(width,height):
        return b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>II',width,height)+bytes(9)

    def test_real_dimensions_not_filename(self):
        self.assertEqual(screenshot_orientation(self.header(1080,2160)), 'portrait')
        self.assertEqual(screenshot_orientation(self.header(2160,1080)), 'landscape')

    def test_missing_or_ambiguous_dimensions(self):
        for png in (b'',bytes(33),self.header(0,2160),self.header(1080,1080)):
            with self.subTest(png=png),self.assertRaises(ValueError):
                screenshot_orientation(png)
