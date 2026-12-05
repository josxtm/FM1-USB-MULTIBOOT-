import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from csv_run_status import classify_csv_run

class CSVRunStatusTests(unittest.TestCase):
 def test_engine_exit_and_completion_are_required(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'result.csv';p.write_text('pitch,onset\n')
   self.assertEqual(classify_csv_run(1,p,inference_complete=True,expected_events=0)['status'],'engine_error')
   self.assertEqual(classify_csv_run(0,p)['status'],'inference_incomplete')
   self.assertEqual(classify_csv_run(None,p)['status'],'inference_incomplete')
   self.assertEqual(classify_csv_run(0,p,inference_complete=True,expected_events=0)['status'],'inference_incomplete')
   self.assertEqual(classify_csv_run(0,p,inference_complete=True,expected_events=0,expected_header=['pitch','onset'])['status'],'valid_empty')
   self.assertEqual(classify_csv_run(0,p,inference_complete=True,expected_events=1,expected_header=['pitch','onset'])['status'],'partial_file')
 def test_valid_notes_partial_and_export_failure(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'result.csv';kw={'inference_complete':True,'expected_events':1,'expected_header':['pitch','onset']}
   self.assertEqual(classify_csv_run(0,p,**kw)['status'],'export_error')
   p.write_text('');self.assertEqual(classify_csv_run(0,p,**kw)['status'],'partial_file')
   p.write_text('pitch,onset\n60,0.5');self.assertEqual(classify_csv_run(0,p,**kw)['status'],'partial_file')
   p.write_text('pitch,onset\n60\n');self.assertEqual(classify_csv_run(0,p,**kw)['status'],'partial_file')
   p.write_text('pitch,onset\n60,0.5\n');self.assertEqual(classify_csv_run(0,p,**kw)['status'],'valid_with_notes')
   self.assertEqual(classify_csv_run(0,p,export_error=True,**kw)['status'],'export_error')
   self.assertEqual(classify_csv_run(0,p,**{**kw,'expected_header':['other']})['status'],'export_error')
