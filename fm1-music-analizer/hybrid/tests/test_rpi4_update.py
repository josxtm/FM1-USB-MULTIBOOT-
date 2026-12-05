import hashlib,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'rpi4'))
import release_manager as manager

class ReleaseManagerTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.source=self.root/'source';self.base=self.root/'base';self.base.mkdir();(self.base/'hybrid').mkdir();(self.base/'hybrid'/'old').write_text('old');(self.base/'jobs').mkdir();(self.base/'jobs'/'original.wav').write_bytes(b'protected')
  name='fm1-music-analizer/hybrid/rpi4/server.py';self.file=self.source/name;self.file.parent.mkdir(parents=True);self.file.write_bytes(b'new')
  self.manifest={'name':'FM1-MUSIC-ANALIZER-RPI4-ARM64','files':{name:{'bytes':3,'sha256':hashlib.sha256(b'new').hexdigest()}}};self.save()
 def save(self): (self.source/'CANDIDATE-MANIFEST.json').write_text(json.dumps(self.manifest))
 def test_update_and_rollback_preserve_jobs(self):
  with patch.object(manager,'require_stopped'):
   backup=manager.update(self.source,self.base)
   self.assertEqual((self.base/'hybrid'/'rpi4'/'server.py').read_bytes(),b'new')
   self.assertEqual((self.base/'jobs'/'original.wav').read_bytes(),b'protected')
   displaced=manager.rollback(self.base,backup)
   self.assertEqual((self.base/'hybrid'/'old').read_text(),'old')
   self.assertTrue((self.base/displaced/'rpi4'/'server.py').exists())
 def test_changed_file_and_unlisted_rejected(self):
  self.file.write_bytes(b'bad')
  with self.assertRaises(ValueError):manager.verify(self.source)
  self.file.write_bytes(b'new');(self.file.parent/'unlisted').write_text('x')
  with self.assertRaises(ValueError):manager.verify(self.source)
 def test_symlink_rejected(self):
  self.file.unlink();self.file.symlink_to(self.base/'hybrid'/'old')
  with self.assertRaises(ValueError):manager.verify(self.source)
 def test_service_must_be_stopped(self):
  with patch.object(manager,'require_stopped',side_effect=ValueError('activo')):
   with self.assertRaises(ValueError):manager.update(self.source,self.base)
  self.assertEqual((self.base/'hybrid'/'old').read_text(),'old')
 def test_bad_rollback_path(self):
  with self.assertRaises(ValueError):manager.rollback(self.base,'../hybrid-backup-x')
 def test_rollback_recovers_interrupted_swap(self):
  backup=self.base/'hybrid-backup-interrupted';(self.base/'hybrid').rename(backup)
  with patch.object(manager,'require_stopped'):
   self.assertEqual(manager.rollback(self.base,backup.name),'restaurado_sin_version_desplazada')
  self.assertEqual((self.base/'hybrid'/'old').read_text(),'old')
  self.assertEqual((self.base/'jobs'/'original.wav').read_bytes(),b'protected')
