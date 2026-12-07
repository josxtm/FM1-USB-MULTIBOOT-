import sys,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cuda_device import configure

class FakeCuda:
 def __init__(self,cap=(6,1),arch=('sm_60',),free=5*1024**3,total=6*1024**3,available=True):self.cap=cap;self.arch=arch;self.free=free;self.total=total;self.available=available;self.fraction=None
 def is_available(self):return self.available
 def get_device_capability(self,index):return self.cap
 def get_arch_list(self):return self.arch
 def mem_get_info(self,index):return self.free,self.total
 def set_per_process_memory_fraction(self,fraction,index):self.fraction=fraction

def fake(cuda,version='12.4'):return SimpleNamespace(cuda=cuda,version=SimpleNamespace(cuda=version))
class CudaTests(unittest.TestCase):
 def test_cpu_does_not_import_cuda(self):self.assertEqual(configure('cpu')['device'],'cpu')
 def test_pascal_cap_and_reserve(self):
  c=FakeCuda();d=configure('cuda',fake(c));self.assertEqual(d['capability'],[6,1]);self.assertEqual(d['device'],'cuda:0');self.assertLessEqual(c.fraction,.8)
 def test_invalid_runtime_and_insufficient_memory(self):
  for c,v in ((FakeCuda(),'13.0'),(FakeCuda(available=False),'12.4'),(FakeCuda(cap=(5,2)),'12.4'),(FakeCuda(arch=('sm_80',)),'12.4'),(FakeCuda(free=100),'12.4')):
   with self.subTest(version=v,cap=c.cap):
    with self.assertRaises(RuntimeError):configure('cuda',fake(c,v))
 def test_unknown_device(self):
  with self.assertRaises(ValueError):configure('automatic')
