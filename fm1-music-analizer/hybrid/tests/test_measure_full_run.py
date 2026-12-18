import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from measure_full_run import process_tree,run,sample
class FullRunResourcesTests(unittest.TestCase):
 @unittest.skipUnless(sys.platform=='linux','/proc requiere Linux')
 def test_current_process_and_memory_are_observable(self):
  self.assertIn(os.getpid(),process_tree(os.getpid()))
  row=sample(os.getpid());self.assertGreaterEqual(row['processes_observed'],1);self.assertGreater(row['rss'],0);self.assertGreater(row['virtual'],0)
 def test_refuses_to_overwrite_results(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);out=root/'out.zip';out.write_bytes(b'original')
   with self.assertRaises(FileExistsError):run(sys.executable,'unused','basic-pitch','unused','0'*64,out,root/'log',root/'report')
   self.assertEqual(out.read_bytes(),b'original')
