"""QA optativo: necesita Dettato 2.0.1, PyTorch y NumPy locales."""
import os, signal, subprocess, sys, tempfile, time, unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import torch
import dettato.transcriber.core as core
from dettato_mmap_experiment import mapped_averages

class MappedTests(unittest.TestCase):
 def test_exact_accumulation_and_cleanup(self):
  torch.manual_seed(4)
  def go():
   x=core._Average(12,torch.device('cpu'),('hidden','stem'))
   for a,b in [(0,8),(3,11),(4,12)]:
    n=b-a; wt=torch.rand(n); pr={k:torch.rand(1,n,88) for k in core.HEADS}; tp={k:torch.rand(1,7,n,88) for k in ('hidden','stem')}
    x.add(a,b,a,0,wt,pr,tp)
   return x.finish()
  torch.manual_seed(4); expected=go()
  with tempfile.TemporaryDirectory() as root:
   torch.manual_seed(4)
   with mapped_averages(root) as sub:
    actual=go();self.assertEqual(len(list(sub.iterdir())),2)
    for k in core.HEADS:self.assertTrue((actual[0][k]==expected[0][k]).all())
    for k in ('hidden','stem'):self.assertTrue(torch.equal(actual[1][k],expected[1][k]))
   self.assertEqual(list(Path(root).iterdir()),[])
 def test_error_cleanup(self):
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaisesRegex(RuntimeError,'fallo'):
    with mapped_averages(root):
     x=core._Average(4,torch.device('cpu'),('hidden',));tp={'hidden':torch.zeros(1,2,4,88)};pr={k:torch.zeros(1,4,88) for k in core.HEADS};x.add(0,4,0,0,torch.ones(4),pr,tp);raise RuntimeError('fallo')
   self.assertEqual(list(Path(root).iterdir()),[])
 def test_disk_exhaustion_cleanup(self):
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaises(OSError):
    with mapped_averages(root), patch('os.posix_fallocate', side_effect=OSError('sin espacio')):
     x=core._Average(4,torch.device('cpu'),('hidden',));x.add(0,4,0,0,torch.ones(4),{k:torch.zeros(1,4,88) for k in core.HEADS},{'hidden':torch.zeros(1,2,4,88)})
   self.assertEqual(list(Path(root).iterdir()),[])
 def test_sigterm_cleanup(self):
  with tempfile.TemporaryDirectory() as root:
   script="import sys,time,torch;import dettato.transcriber.core as c;from dettato_mmap_experiment import mapped_averages\nwith mapped_averages(sys.argv[1]):\n x=c._Average(4,torch.device('cpu'),('hidden',));x.add(0,4,0,0,torch.ones(4),{k:torch.zeros(1,4,88) for k in c.HEADS},{'hidden':torch.zeros(1,2,4,88)});print('READY',flush=True);time.sleep(60)"
   env=dict(os.environ,PYTHONPATH=str(Path(__file__).resolve().parents[1]))
   proc=subprocess.Popen([sys.executable,'-c',script,root],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   try:
    self.assertEqual(proc.stdout.readline().strip(),'READY');proc.send_signal(signal.SIGTERM);proc.communicate(timeout=10)
    self.assertNotEqual(proc.returncode,0);self.assertEqual(list(Path(root).iterdir()),[])
   finally:
    if proc.poll() is None:proc.kill();proc.communicate()

if __name__=='__main__':unittest.main()
