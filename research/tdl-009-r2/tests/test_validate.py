import unittest,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
from validate_l0r2 import validate
C='R2_CASE 1 DecBr pc=0x100 requested=1 engine=3 interp=3 engine_due=true interp_due=false result=ALIGNED\nR2_RESULT 1 DecBr MATCH\nL0: 1 runs, 0 differing; kinds with differences: []\n'
class Gate(unittest.TestCase):
 def test_valid(self):self.assertEqual(validate(C,0,1)['verdict'],'PASS')
 def test_failed_process(self):self.assertNotEqual(validate(C,134,1)['verdict'],'PASS')
 def test_missing_case(self):self.assertNotEqual(validate(C,0,1358)['verdict'],'PASS')
 def test_count_mismatch(self):self.assertNotEqual(validate(C.replace('interp=3','interp=2'),0,1)['verdict'],'PASS')
 def test_zero(self):self.assertNotEqual(validate(C.replace('engine=3 interp=3','engine=0 interp=0'),0,1)['verdict'],'PASS')
 def test_dup(self):self.assertNotEqual(validate(C+C,0,1)['verdict'],'PASS')
 def test_unaligned(self):self.assertNotEqual(validate(C.replace('result=ALIGNED','result=UNALIGNED'),0,1)['verdict'],'PASS')
 def test_diff(self):self.assertNotEqual(validate(C.replace('MATCH','DIFF'),0,1)['verdict'],'PASS')
 def test_label_mismatch(self):self.assertNotEqual(validate(C.replace('RESULT 1 DecBr','RESULT 1 BitIns'),0,1)['verdict'],'PASS')
 def test_historical_no_pass(self):self.assertNotEqual(validate('L0: 1358 runs, 0 differing;',0)['verdict'],'PASS')
if __name__=='__main__':unittest.main(verbosity=2)
