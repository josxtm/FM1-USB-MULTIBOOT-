"""Experimental LAN backend: explicit engines, one subprocess, no automatic corrections."""
import argparse,fcntl,hmac,ipaddress,json,os,queue,shutil,signal,ssl,struct,subprocess,sys,threading,time,uuid,wave,zipfile
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path

HERE=Path(__file__).resolve().parent
HYBRID=HERE.parent
sys.path.insert(0,str(HYBRID))
from pipeline import check_wav,digest

ALLOWED_RESULTS={'events.json':'application/json','events.csv':'text/csv','events.mid':'audio/midi','report.json':'application/json'}
TERMINAL={'completed','failed','cancelled','interrupted'}
_CPU_LOCK=threading.Lock()
_CPU_PREVIOUS=None

def cpu_utilization():
 global _CPU_PREVIOUS
 try:
  fields=Path('/proc/stat').read_text().splitlines()[0].split()
  if fields[0]!='cpu':return None
  nums=[int(n) for n in fields[1:]];total=sum(nums[:8]);idle=nums[3]+nums[4]
  with _CPU_LOCK:
   old=_CPU_PREVIOUS;_CPU_PREVIOUS=(total,idle)
  if old is None or total<=old[0]:return None
  return round(100*(1-(idle-old[1])/(total-old[0])),1)
 except (OSError,ValueError,IndexError):return None

def process_rss(pid):
 try:
  for line in Path('/proc',str(pid),'status').read_text().splitlines():
   if line.startswith('VmRSS:'):return int(line.split()[1])*1024
 except (OSError,ValueError):pass
 return None

def cgroup_memory(root=None):
 """Report cgroup v2 memory counters; unknown values remain null."""
 try:
  if root is None:
   line=next(x for x in Path('/proc/self/cgroup').read_text().splitlines() if x.startswith('0::'))
   relative=line.split('::',1)[1].lstrip('/')
   if '..' in Path(relative).parts:return None
   root=Path('/sys/fs/cgroup')/relative
  root=Path(root);values={}
  for name in ('memory.current','memory.peak','memory.max','memory.swap.current','memory.swap.max'):
   try:
    raw=(root/name).read_text().strip();values[name]=int(raw) if raw.isdigit() else None
   except OSError:values[name]=None
  try:
   values['memory.events']={k:int(v) for k,v in (line.split() for line in (root/'memory.events').read_text().splitlines())}
  except (OSError,ValueError):values['memory.events']=None
  return values
 except (OSError,StopIteration,ValueError):return None

def diagnostics(root):
 values={}
 try:
  entries={line.split(':',1)[0]:int(line.split()[1])*1024 for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemTotal:','MemAvailable:','SwapTotal:','SwapFree:','Cached:'))}
  values['ram_total_bytes']=entries['MemTotal'];values['ram_available_bytes']=entries['MemAvailable'];values['swap_total_bytes']=entries.get('SwapTotal');values['swap_libre_bytes']=entries.get('SwapFree');values['cache_bytes']=entries.get('Cached')
 except (OSError,ValueError,KeyError):values.update(ram_total_bytes=None,ram_available_bytes=None)
 try:values['temperature_c']=int(Path('/sys/class/thermal/thermal_zone0/temp').read_text())/1000
 except (OSError,ValueError):values['temperature_c']=None
 try:values['load_1m']=os.getloadavg()[0]
 except OSError:values['load_1m']=None
 values['cpu_utilizacion_porcentaje']=cpu_utilization();values['disk_free_bytes']=shutil.disk_usage(root).free;values['cgroup_v2']=cgroup_memory();values['rss_servidor_bytes']=process_rss(os.getpid())
 try:
  p=subprocess.run(['vcgencmd','get_throttled'],capture_output=True,text=True,timeout=2,check=True);values['throttling']=p.stdout.strip()
 except (OSError,subprocess.SubprocessError):values['throttling']=None
 return values

def require_private_address(addr):
 ip=ipaddress.ip_address(addr)
 if not (ip.is_loopback or (ip.is_private and not ip.is_unspecified and not ip.is_link_local)):raise ValueError('bind must be loopback or a specific private LAN address')
 return addr

class Jobs:
 def __init__(self,root,engines,*,max_bytes=100*1024*1024,ram_limit=2560*1024*1024,min_available=512*1024*1024,min_disk=1024*1024*1024,max_temp_c=80,python=sys.executable):
  self.root=Path(root).expanduser()
  if self.root.is_symlink():raise ValueError('job directory cannot be a symlink')
  self.root=self.root.resolve();self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
  if self.root.is_symlink() or self.root.stat().st_mode & 0o077:raise ValueError('job directory must be private (0700)')
  if not isinstance(engines,dict) or any(name not in ('basic-pitch','dettato') or not isinstance(cfg,dict) or not isinstance(cfg.get('model'),str) or not isinstance(cfg.get('sha256'),str) or len(cfg['sha256'])!=64 or any(c not in '0123456789abcdef' for c in cfg['sha256']) for name,cfg in engines.items()):raise ValueError('invalid engine configuration')
  lock_path=self.root/'.service.lock'
  if lock_path.is_symlink():raise ValueError('unsafe lock file')
  self.lock_file=lock_path.open('a+');os.chmod(lock_path,0o600)
  try:fcntl.flock(self.lock_file.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  except OSError:self.lock_file.close();raise ValueError('another service already owns this job directory')
  self.engines=engines;self.max_bytes=max_bytes;self.ram_limit=ram_limit;self.min_available=min_available;self.min_disk=min_disk;self.max_temp_c=max_temp_c;self.python=python
  self.lock=threading.RLock();self.items={};self.processes={};self.verified_engines={};self.reserved_bytes=0;self.queue=queue.Queue(maxsize=10)
  for folder in self.root.iterdir():
   if folder.is_dir() and not folder.is_symlink() and (folder/'meta.json').is_file():
    try:
     data=json.loads((folder/'meta.json').read_text());jid=folder.name
     if len(jid)!=32 or any(c not in '0123456789abcdef' for c in jid) or data.get('id')!=jid:continue
     if data.get('state') not in TERMINAL:
      data.update(state='interrupted',error='servicio reiniciado durante el trabajo');self._save(jid,data)
      for tmp in folder.glob('.fm1-*.tmp'):tmp.unlink(missing_ok=True)
     self.items[jid]=data
    except (OSError,ValueError,TypeError):continue
  threading.Thread(target=self._worker,daemon=True).start()
 def _save(self,jid,data):
  folder=self.root/jid;tmp=folder/'meta.tmp'
  with tmp.open('w',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False);f.flush();os.fsync(f.fileno())
  os.chmod(tmp,0o600);os.replace(tmp,folder/'meta.json')
 def _set(self,jid,**changes):
  with self.lock:
   data=self.items[jid];data.update(changes);self._save(jid,data)
 def submit(self,engine,stream,size):
  if engine not in self.engines:raise ValueError('motor no configurado')
  if not 0<size<=self.max_bytes:raise ValueError('tamaño de WAV no permitido')
  health=diagnostics(self.root)
  with self.lock:
   if self.queue.full():raise ValueError('cola llena')
   if health['disk_free_bytes']<self.min_disk+self.reserved_bytes+size*2:raise ValueError('espacio insuficiente')
   self.reserved_bytes+=size*2
  jid=uuid.uuid4().hex;folder=self.root/jid
  try:
   folder.mkdir(mode=0o700)
   with (folder/'input.wav').open('xb') as f:
    remaining=size
    while remaining:
     chunk=stream.read(min(65536,remaining))
     if not chunk:raise ValueError('carga incompleta')
     f.write(chunk);remaining-=len(chunk)
   os.chmod(folder/'input.wav',0o600)
   check_wav(folder/'input.wav')
   data={'id':jid,'engine':engine,'state':'queued','created':time.time(),'started':None,'finished':None,'error':None}
   with self.lock:
    if self.queue.full():raise ValueError('cola llena')
    self.items[jid]=data;self._save(jid,data);self.queue.put_nowait(jid)
  except Exception:
   with self.lock:self.items.pop(jid,None)
   if folder.is_dir() and not folder.is_symlink():shutil.rmtree(folder)
   raise
  finally:
   with self.lock:self.reserved_bytes-=size*2
  return jid
 def _worker(self):
  while True:
   jid=self.queue.get()
   try:self._execute(jid)
   except Exception:
    with self.lock:
     proc=self.processes.pop(jid,None)
     if proc is not None and proc.poll() is None:
      try:os.killpg(proc.pid,signal.SIGKILL)
      except ProcessLookupError:pass
     if jid in self.items:self._set(jid,state='failed',finished=time.time(),stage=None,error='fallo interno del trabajador')
   finally:self.queue.task_done()
 def _execute(self,jid):
  with self.lock:
   if self.items.get(jid,{}).get('state')!='queued':return
   health=diagnostics(self.root)
   if health['ram_available_bytes'] is None or health['ram_available_bytes']<self.min_available or health['disk_free_bytes']<self.min_disk or (health['temperature_c'] is not None and health['temperature_c']>=self.max_temp_c):
    self._set(jid,state='failed',finished=time.time(),error='recursos insuficientes o temperatura elevada');return
   engine=self.items[jid]['engine'];cfg=self.engines[engine];model=Path(cfg['model']);expected=cfg['sha256'];python=cfg.get('python',self.python)
   if not model.is_file() or len(expected)!=64 or digest(model)!=expected:
    self._set(jid,state='failed',finished=time.time(),error='modelo o manifiesto ausente o hash incorrecto');return
   folder=self.root/jid;log=folder/'engine.log';out=folder/'result.zip'
   cmd=[python,str(HERE/'worker.py'),str(self.ram_limit),python,str(HERE/'run_engine.py'),str(folder/'input.wav'),engine,str(model),expected,str(out)]
   try:
    with log.open('wb') as f:
     os.chmod(log,0o600);proc=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,'HOME':str(folder),'HF_HUB_OFFLINE':'1','PIP_NO_INDEX':'1','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1'})
    self.processes[jid]=proc;self._set(jid,state='analysing',started=time.time(),stage='inferencia y exportación')
   except (OSError,ValueError):
    self._set(jid,state='failed',finished=time.time(),stage=None,error='no se pudo iniciar el motor');return
  try:
   resource_failure=None
   while True:
    try:rc=proc.wait(timeout=2);break
    except subprocess.TimeoutExpired:
     current=diagnostics(self.root)
     if current['disk_free_bytes']<self.min_disk or (current['temperature_c'] is not None and current['temperature_c']>=self.max_temp_c):
      resource_failure='espacio insuficiente o temperatura elevada durante análisis'
      try:os.killpg(proc.pid,signal.SIGKILL)
      except ProcessLookupError:pass
      rc=proc.wait();break
   for tmp in folder.glob('.fm1-*.tmp'):tmp.unlink(missing_ok=True)
   with self.lock:
    self.processes.pop(jid,None)
    if self.items[jid]['state']=='cancelling':out.unlink(missing_ok=True);(folder/'summary.json').unlink(missing_ok=True);(folder/'summary.tmp').unlink(missing_ok=True);self._set(jid,state='cancelled',finished=time.time(),stage=None);return
    if resource_failure:self._set(jid,state='failed',finished=time.time(),stage=None,error=resource_failure);return
    if rc!=0 or not (folder/'summary.json').is_file() or not out.is_file() or out.is_symlink() or not zipfile.is_zipfile(out):out.unlink(missing_ok=True);(folder/'summary.tmp').unlink(missing_ok=True);self._set(jid,state='failed',finished=time.time(),stage=None,error='fallo del motor o exportación; consultar registro local');return
    with zipfile.ZipFile(out) as z:
     names=z.namelist()
     if len(names)!=len(set(names)) or z.testzip() is not None or not set(ALLOWED_RESULTS).issubset(names):raise ValueError('ZIP incompleto')
    summary=json.loads((folder/'summary.json').read_text())
    if summary.get('motor')!=engine or summary.get('modelo_sha256')!=expected:raise ValueError('invalid verified summary')
    self.verified_engines[engine]=expected
    self._set(jid,state='completed',finished=time.time(),stage=None,resumen=summary)
  except Exception:
   with self.lock:self.processes.pop(jid,None);out.unlink(missing_ok=True);(folder/'summary.json').unlink(missing_ok=True);(folder/'summary.tmp').unlink(missing_ok=True);self._set(jid,state='failed',finished=time.time(),stage=None,error='fallo de ejecución o validación')
 def engine_status(self,name):
  cfg=self.engines.get(name)
  if cfg is None:return {'estado':'NO INSTALADO'}
  python=cfg.get('python',self.python)
  if not shutil.which(python):return {'estado':'INCOMPATIBLE','motivo':'intérprete no disponible'}
  path=Path(cfg['model'])
  if not path.is_file():return {'estado':'MODELO AUSENTE'}
  try:
   if digest(path)!=cfg['sha256']:return {'estado':'MODELO CORRUPTO'}
   if name=='dettato':
    expected=json.loads(path.read_text());needed={f'{stage}/{file}' for stage in ('dettato','dettato-evidence','dettato-grouper','dettato-drums') for file in ('config.json','model.safetensors')}
    if not isinstance(expected,dict) or set(expected)!=needed:return {'estado':'MODELO CORRUPTO'}
    for file,sha in expected.items():
     component=path.parent/file
     if not component.is_file():return {'estado':'MODELO AUSENTE'}
     if digest(component)!=sha:return {'estado':'MODELO CORRUPTO'}
  except (OSError,ValueError,TypeError):return {'estado':'MODELO CORRUPTO'}
  return {'estado':'DISPONIBLE' if self.verified_engines.get(name)==cfg['sha256'] else 'PENDIENTE DE VALIDACIÓN','modelo_sha256':cfg['sha256']}
 def cancel(self,jid):
  with self.lock:
   row=self.items[jid]
   if row['state']=='queued':self._set(jid,state='cancelled',finished=time.time());return
   if row['state']!='analysing':raise ValueError('trabajo no cancelable')
   proc=self.processes[jid];self._set(jid,state='cancelling')
   try:os.killpg(proc.pid,signal.SIGTERM)
   except ProcessLookupError:pass
   def kill():
    try:
     if proc.poll() is None:os.killpg(proc.pid,signal.SIGKILL)
    except ProcessLookupError:pass
   timer=threading.Timer(3,kill);timer.daemon=True;timer.start()
 def delete(self,jid):
  with self.lock:
   if self.items[jid]['state'] not in TERMINAL:raise ValueError('cancele antes de eliminar')
   shutil.rmtree(self.root/jid);del self.items[jid]

def make_handler(jobs,token):
 class Handler(BaseHTTPRequestHandler):
  def setup(self):
   super().setup();self.connection.settimeout(30)
  def log_message(self,*args):pass
  def _json(self,status,data):
   data=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
  def _auth(self):
   try:ip=ipaddress.ip_address(self.client_address[0]);private=ip.is_private or ip.is_loopback
   except ValueError:private=False
   return private and hmac.compare_digest(self.headers.get('Authorization',''), 'Bearer '+token)
  def _parts(self):return self.path.split('?',1)[0].strip('/').split('/')
  def do_GET(self):
   if self.path=='/':
    data=(HERE/'index.html').read_bytes();self.send_response(200);self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'");self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data);return
   if not self._auth():return self._json(401,{'error':'no autorizado'})
   parts=self._parts()
   if parts==['api','health']:
    with jobs.lock:
     active=[{'id':v['id'],'motor':v['engine'],'estado':v['state'],'rss_proceso_bytes':process_rss(jobs.processes[v['id']].pid) if v['id'] in jobs.processes else None} for v in jobs.items.values() if v['state'] in ('analysing','cancelling')]
    return self._json(200,{'diagnostico':diagnostics(jobs.root),'servicio':'activo','trabajo_activo':active})
   if parts==['api','jobs']:
    with jobs.lock:return self._json(200,{'jobs':list(jobs.items.values())})
   if parts==['api','engines']:
    return self._json(200,{name:jobs.engine_status(name) for name in ('basic-pitch','dettato')})
   if len(parts)==4 and parts[:2]==['api','jobs'] and parts[3]=='log':
    jid=parts[2]
    with jobs.lock:
     if jid not in jobs.items:return self._json(404,{'error':'trabajo desconocido'})
     path=jobs.root/jid/'engine.log'
     if not path.is_file():return self._json(404,{'error':'registro no disponible'})
     with path.open('rb') as f:f.seek(0,2);size=f.tell();f.seek(max(0,size-32768));text=f.read().decode('utf-8','replace')
     return self._json(200,{'log':text})
   if len(parts)==5 and parts[:2]==['api','jobs'] and parts[3]=='result' and parts[4] in ALLOWED_RESULTS:
    jid,name=parts[2],parts[4]
    with jobs.lock:
     if jobs.items.get(jid,{}).get('state')!='completed':return self._json(404,{'error':'resultado no disponible'})
     path=jobs.root/jid/'result.zip'
     if path.is_symlink():return self._json(400,{'error':'archivo de resultado inseguro'})
     archive=zipfile.ZipFile(path)
    with archive as z:
     info=z.getinfo(name)
     if info.file_size>64*1024*1024:return self._json(413,{'error':'archivo demasiado grande'})
     self.send_response(200);self.send_header('Content-Type',ALLOWED_RESULTS[name]);self.send_header('Content-Disposition','attachment; filename="'+name+'"');self.send_header('Content-Length',str(info.file_size));self.end_headers()
     with z.open(info) as f:shutil.copyfileobj(f,self.wfile,65536)
    return
   return self._json(404,{'error':'ruta desconocida'})
  def do_POST(self):
   if not self._auth():return self._json(401,{'error':'no autorizado'})
   parts=self._parts()
   try:
    self.connection.settimeout(30)
    if parts==['api','jobs']:
     if self.headers.get('Transfer-Encoding'):raise ValueError('transferencia por fragmentos no admitida')
     size=int(self.headers.get('Content-Length','0'));jid=jobs.submit(self.headers.get('X-Engine',''),self.rfile,size);return self._json(201,{'id':jid})
    if len(parts)==4 and parts[:2]==['api','jobs'] and parts[3]=='cancel':jobs.cancel(parts[2]);return self._json(200,{'status':'cancelación solicitada'})
   except (ValueError,KeyError,OSError,EOFError,wave.Error,struct.error) as exc:return self._json(400,{'error':str(exc)})
   return self._json(404,{'error':'ruta desconocida'})
  def do_DELETE(self):
   if not self._auth():return self._json(401,{'error':'no autorizado'})
   parts=self._parts()
   try:
    if len(parts)==3 and parts[:2]==['api','jobs']:jobs.delete(parts[2]);return self._json(200,{'status':'eliminado'})
   except (ValueError,KeyError,OSError,EOFError,wave.Error,struct.error) as exc:return self._json(400,{'error':str(exc)})
   return self._json(404,{'error':'ruta desconocida'})
 return Handler

class LimitedHTTPServer(ThreadingHTTPServer):
 daemon_threads=True
 request_queue_size=16
 def __init__(self,address,handler,*,max_clients=16):
  self._slots=threading.BoundedSemaphore(max_clients);super().__init__(address,handler)
 def process_request(self,request,client_address):
  if not self._slots.acquire(blocking=False):self.shutdown_request(request);return
  try:super().process_request(request,client_address)
  except Exception:self._slots.release();raise
 def process_request_thread(self,request,client_address):
  try:super().process_request_thread(request,client_address)
  finally:self._slots.release()

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());token_path=Path(cfg['token_file'])
 if token_path.stat().st_mode & 0o077:raise ValueError('token file must be private (0600)')
 token=token_path.read_text().strip()
 if len(token)<32:raise ValueError('token too short')
 if os.geteuid()==0:raise ValueError('do not run as root')
 bind=require_private_address(cfg.get('bind','127.0.0.1'))
 if not ipaddress.ip_address(bind).is_loopback and (not cfg.get('tls_cert') or not cfg.get('tls_key')):raise ValueError('TLS certificate and key required for LAN access')
 jobs=Jobs(cfg['data_dir'],cfg['engines'],max_bytes=cfg.get('max_upload_bytes',100*1024*1024),ram_limit=cfg.get('analysis_address_space_bytes',2560*1024*1024),min_available=cfg.get('min_available_bytes',512*1024*1024),min_disk=cfg.get('min_disk_bytes',1024*1024*1024),max_temp_c=cfg.get('max_temp_c',80))
 server=LimitedHTTPServer((bind,cfg.get('port',8765)),make_handler(jobs,token))
 if not ipaddress.ip_address(bind).is_loopback:
  if not cfg.get('tls_cert') or not cfg.get('tls_key'):raise ValueError('TLS certificate and key required for LAN access')
  if Path(cfg['tls_key']).stat().st_mode & 0o077:raise ValueError('TLS private key must be private (0600)')
  context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.minimum_version=ssl.TLSVersion.TLSv1_2;context.load_cert_chain(cfg['tls_cert'],cfg['tls_key']);server.socket=context.wrap_socket(server.socket,server_side=True)
 server.serve_forever()
if __name__=='__main__':main()
