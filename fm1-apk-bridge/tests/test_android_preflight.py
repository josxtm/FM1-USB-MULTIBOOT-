import subprocess
import unittest
from checks.android_preflight import inspect

class AndroidPreflightTests(unittest.TestCase):
    def check(self, values, serial='emulator-5554'):
        calls=[]
        def fake(cmd,**kwargs):
            calls.append(cmd)
            if not values: raise AssertionError('unexpected command')
            x=values.pop(0)
            if isinstance(x,Exception): raise x
            return subprocess.CompletedProcess(cmd,0,stdout=x,stderr='')
        result=inspect(serial,adb='/test/adb',runner=fake)
        self.assertTrue(all(c[:3]==['/test/adb','-s',serial] for c in calls))
        return result
    def test_good_fixture(self):
        self.assertEqual(self.check(['device','1','1','35','x86_64','feature:android.software.midi'])['status'],'AVD_PREFLIGHT_ONLY')
    def test_physical_serial(self): self.assertEqual(self.check([],serial='ABCD123')['reason'],'explicit_avd_serial_required')
    def test_not_emulator(self): self.assertEqual(self.check(['device','0'])['reason'],'not_confirmed_emulator')
    def test_not_booted(self): self.assertEqual(self.check(['device','1','0'])['reason'],'avd_boot_incomplete')
    def test_wrong_api(self): self.assertEqual(self.check(['device','1','1','33','x86_64'])['reason'],'outside_initial_avd_matrix')
    def test_no_midi(self): self.assertEqual(self.check(['device','1','1','31','x86_64','feature:other'])['reason'],'android_midi_feature_missing')
    def test_timeout(self): self.assertEqual(self.check([subprocess.TimeoutExpired('adb',10)])['reason'],'adb_command_failed')
