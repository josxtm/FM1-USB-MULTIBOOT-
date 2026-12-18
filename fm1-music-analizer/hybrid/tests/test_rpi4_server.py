import http.client,io,json,sys,tempfile,threading,unittest,wave
from pathlib import Path
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'rpi4'))
from server import Jobs,make_handler,require_private_address

def observe_pid(pid, original_start):
 """Una identidad se define por PID y tiempo de creación de /proc."""
 try:
  parts=Path('/proc',str(pid),'stat').read_text().rsplit(') ',1)[1].split()
 except (FileNotFoundError,ProcessLookupError):
  return 'gone'
 if parts[19]!=original_start:return 'reused'
 return 'zombie' if parts[0]=='Z' else 'alive'

def wait_original_exit(pid,original_start,timeout):
 import time
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  if observe_pid(pid,original_start) in ('gone','reused','zombie'):return True
  time.sleep(.025)
 return observe_pid(pid,original_start) in ('gone','reused','zombie')
class RaspberryBackendTests(unittest.TestCase):
 def test_https_validates_local_identity_and_authentication(self):
  import shutil,ssl,subprocess
  if not shutil.which('openssl'):self.skipTest('openssl no disponible')
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);key=root/'key.pem';cert=root/'cert.pem'
   subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',str(key),'-out',str(cert)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
   jobs=Jobs(root/'jobs',{},min_disk=0,min_available=0)
   srv=ThreadingHTTPServer(('127.0.0.1',0),make_handler(jobs,'x'*40))
   context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.minimum_version=ssl.TLSVersion.TLSv1_2;context.load_cert_chain(cert,key);srv.socket=context.wrap_socket(srv.socket,server_side=True)
   thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
   try:
    trust=ssl.create_default_context(cafile=str(cert))
    conn=http.client.HTTPSConnection('localhost',srv.server_port,context=trust,timeout=5)
    conn.request('GET','/api/jobs');response=conn.getresponse();self.assertEqual(response.status,401);response.read()
    conn.request('GET','/api/jobs',headers={'Authorization':'Bearer '+'x'*40});response=conn.getresponse();self.assertEqual(response.status,200);response.read();conn.close()
    bad=http.client.HTTPSConnection('127.0.0.1',srv.server_port,context=trust,timeout=5)
    with self.assertRaises(ssl.SSLCertVerificationError):bad.request('GET','/')
    bad.close()
   finally:srv.shutdown();srv.server_close();thread.join()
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
    for method,path in [('POST','/api/jobs/'+'a'*32+'/cancel'),('DELETE','/api/jobs/'+'a'*32),('GET','/api/jobs/'+'a'*32+'/result/events.json')]:
     conn.request(method,path);r=conn.getresponse();self.assertEqual(r.status,401);r.read()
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
  import server,shutil
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);model=root/'model';model.write_bytes(b'model');(root/'run_engine.py').write_text('import time\ntime.sleep(30)\n');shutil.copy(server.HERE/'worker.py',root/'worker.py')
   buf=io.BytesIO()
   with wave.open(buf,'wb') as w:w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(bytes(3200))
   with patch.object(server,'HYBRID',root),patch.object(server,'HERE',root):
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
 def test_cgroup_reports_unknown_and_counters(self):
  from server import cgroup_memory
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'memory.current').write_text('123\n');(root/'memory.max').write_text('max\n');(root/'memory.events').write_text('oom 2\noom_kill 1\n')
   result=cgroup_memory(root);self.assertEqual(result['memory.current'],123);self.assertIsNone(result['memory.max']);self.assertIsNone(result['memory.peak']);self.assertEqual(result['memory.events']['oom_kill'],1)
 def test_engine_status_never_assumes_model_availability(self):
  import hashlib
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);model=p/'model';sha=hashlib.sha256(b'model').hexdigest();jobs=Jobs(p/'jobs',{'basic-pitch':{'model':str(model),'sha256':sha}},min_disk=0,min_available=0)
   self.assertEqual(jobs.engine_status('dettato')['estado'],'NO INSTALADO');self.assertEqual(jobs.engine_status('basic-pitch')['estado'],'MODELO AUSENTE')
   model.write_bytes(b'wrong');self.assertEqual(jobs.engine_status('basic-pitch')['estado'],'MODELO CORRUPTO')
   model.write_bytes(b'model');self.assertEqual(jobs.engine_status('basic-pitch')['estado'],'PENDIENTE DE VALIDACIÓN')
 @unittest.skipUnless(sys.platform=='linux','Linux parent-death control')
 def test_worker_stops_when_parent_process_exits(self):
  import os,signal,subprocess,time
  worker=Path(__file__).resolve().parents[1]/'rpi4'/'worker.py'
  parent='import subprocess,sys,time; p=subprocess.Popen([sys.executable,sys.argv[1],str(1024**3),sys.executable,"-c","import time;time.sleep(30)"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True); print(p.pid,flush=True);sys.stdin.readline();time.sleep(.5)'
  proc=subprocess.Popen([sys.executable,'-c',parent,str(worker)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  pid=int(proc.stdout.readline().strip())
  start=Path('/proc',str(pid),'stat').read_text().rsplit(') ',1)[1].split()[19]
  try:
   proc.stdin.write('continue\n');proc.stdin.flush();proc.stdin.close()
   self.assertEqual(proc.wait(timeout=5),0)
   self.assertTrue(wait_original_exit(pid,start,3),'worker survived parent exit')
  finally:
   if proc.poll() is None:proc.kill();proc.wait()
   proc.stdin.close();proc.stdout.close();proc.stderr.close()
   if observe_pid(pid,start)=='alive':
    try:os.kill(pid,signal.SIGKILL)
    except ProcessLookupError:pass
 @unittest.skipUnless(sys.platform=='linux','Linux process control')
 def test_exit_observer_rejects_live_worker(self):
  import subprocess
  proc=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'])
  try:
   start=Path('/proc',str(proc.pid),'stat').read_text().rsplit(') ',1)[1].split()[19]
   self.assertFalse(wait_original_exit(proc.pid,start,.15),'live worker must fail termination check')
  finally:proc.terminate();proc.wait(timeout=5)
