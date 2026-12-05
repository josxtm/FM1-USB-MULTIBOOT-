import http.client,io,json,sys,tempfile,threading,unittest,wave
from pathlib import Path
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'rpi4'))
from server import Jobs,make_handler,require_private_address
class RaspberryBackendTests(unittest.TestCase):
 def test_binding_and_authenticated_http(self):
  self.assertEqual(require_private_address('127.0.0.1'),'127.0.0.1')
  for address in ('0.0.0.0','8.8.8.8','169.254.1.1'):
   with self.assertRaises(ValueError):require_private_address(address)
  with tempfile.TemporaryDirectory() as d:
   jobs=Jobs(Path(d)/'jobs',{},min_disk=0,min_available=0)
   server=ThreadingHTTPServer(('127.0.0.1',0),make_handler(jobs,'x'*40));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
   try:
    conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
    conn.request('GET','/api/jobs');r=conn.getresponse();self.assertEqual(r.status,401);r.read()
    conn.request('GET','/api/jobs',headers={'Authorization':'Bearer '+'x'*40});r=conn.getresponse();self.assertEqual(r.status,200);self.assertEqual(json.loads(r.read()),{'jobs':[]})
    conn.request('POST','/api/jobs',body=b'bad',headers={'Authorization':'Bearer '+'x'*40,'X-Engine':'unknown'});r=conn.getresponse();self.assertEqual(r.status,400);r.read()
    conn.request('GET','/api/jobs/../../result/events.json',headers={'Authorization':'Bearer '+'x'*40});r=conn.getresponse();self.assertEqual(r.status,404);r.read();conn.close()
   finally:server.shutdown();server.server_close();thread.join()
 def test_invalid_wav_and_restart_recovery(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'jobs';jobs=Jobs(root,{'basic-pitch':{'model':'/missing','sha256':'0'*64}},min_disk=0,min_available=0)
   with self.assertRaises((ValueError,EOFError)):jobs.submit('basic-pitch',io.BytesIO(b'invalid'),7)
   self.assertEqual([x.name for x in root.iterdir()],['.service.lock'])
   buf=io.BytesIO()
   with wave.open(buf,'wb') as w:w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(bytes(3200))
   jid=jobs.submit('basic-pitch',io.BytesIO(buf.getvalue()),len(buf.getvalue()));jobs.queue.join();self.assertEqual(jobs.items[jid]['state'],'failed');self.assertIn('modelo',jobs.items[jid]['error'])
   jobs._set(jid,state='analysing')
   with self.assertRaises(ValueError):Jobs(root,{},min_disk=0,min_available=0)
   jobs.lock_file.close()
   recovered=Jobs(root,{'basic-pitch':{'model':'/missing','sha256':'0'*64}},min_disk=0,min_available=0)
   self.assertEqual(recovered.items[jid]['state'],'interrupted')
   recovered.delete(jid);self.assertFalse((root/jid).exists())
 def test_cancellation_releases_worker_lock(self):
  import hashlib,time
  from unittest.mock import patch
  import server
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);model=root/'model';model.write_bytes(b'model');(root/'pipeline.py').write_text('import time\ntime.sleep(30)\n')
   buf=io.BytesIO()
   with wave.open(buf,'wb') as w:w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(bytes(3200))
   with patch.object(server,'HYBRID',root):
    jobs=Jobs(root/'jobs',{'basic-pitch':{'model':str(model),'sha256':hashlib.sha256(b'model').hexdigest()}},min_disk=0,min_available=0,max_temp_c=100)
    jid=jobs.submit('basic-pitch',io.BytesIO(buf.getvalue()),len(buf.getvalue()));deadline=time.time()+5
    while jobs.items[jid]['state']=='queued' and time.time()<deadline:time.sleep(.01)
    self.assertEqual(jobs.items[jid]['state'],'analysing');start=time.monotonic();jobs.cancel(jid);self.assertLess(time.monotonic()-start,2);jobs.queue.join();self.assertEqual(jobs.items[jid]['state'],'cancelled')
 def test_slow_upload_does_not_lock_job_control(self):
  import time
  with tempfile.TemporaryDirectory() as d:
   jobs=Jobs(Path(d)/'jobs',{'basic-pitch':{'model':'/missing','sha256':'0'*64}},min_disk=0,min_available=0)
   buf=io.BytesIO()
   with wave.open(buf,'wb') as w:w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(bytes(3200))
   ready=threading.Event();release=threading.Event()
   class Slow(io.BytesIO):
    def read(self,n=-1):ready.set();release.wait(3);return super().read(n)
   stream=Slow(buf.getvalue());errors=[]
   def upload():
    try:jobs.submit('basic-pitch',stream,len(buf.getvalue()))
    except Exception as exc:errors.append(exc)
   thread=threading.Thread(target=upload);thread.start();self.assertTrue(ready.wait(2))
   acquired=jobs.lock.acquire(timeout=.5)
   if acquired:jobs.lock.release()
   release.set();thread.join(5);self.assertTrue(acquired);self.assertFalse(errors);jobs.queue.join()
 def test_rejects_malformed_engine_configuration(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):Jobs(Path(d)/'jobs',{'other':{}},min_disk=0,min_available=0)
