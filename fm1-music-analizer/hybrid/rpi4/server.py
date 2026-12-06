"""Experimental LAN backend: explicit engines, one subprocess, no automatic corrections."""
import argparse,hmac,ipaddress,json,os,queue,shutil,signal,ssl,struct,subprocess,sys,threading,time,uuid,wave,zipfile
from contextlib import ExitStack,contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path

HERE=Path(__file__).resolve().parent
HYBRID=HERE.parent
sys.path.insert(0,str(HYBRID))
from pipeline import check_wav,digest
from backend_files import WINDOWS,create_private_directory,job_root,lock_jobs,require_private,write_metadata

if WINDOWS:
 import pywintypes,win32api,win32con,win32process
 from windows_worker import start_worker

ALLOWED_RESULTS={'events.json':'application/json','events.csv':'text/csv','events.mid':'audio/midi','report.json':'application/json'}
TERMINAL={'completed','failed','cancelled','interrupted'}
_CPU_LOCK=threading.Lock()
_CPU_PREVIOUS=None
DEFAULT_RAM_LIMIT=(6*1024**3 if WINDOWS else 2560*1024**2)

@contextmanager
def linux_worker(command,limit,log,env):
 with log.open('xb') as f:
  os.chmod(log,0o600)
  proc=subprocess.Popen([command[0],str(HERE/'worker.py'),str(limit),*command],
                        stdout=f,stderr=subprocess.STDOUT,start_new_session=True,env=env)
 try:yield proc
 finally:
  if proc.poll() is None:stop_worker(proc)
  proc.wait()

def stop_worker(proc,*,gentle=False):
 if WINDOWS:
  proc.terminate()
 else:
  try:os.killpg(proc.pid,signal.SIGTERM if gentle else signal.SIGKILL)
  except ProcessLookupError:pass

def discard_outputs(folder):
 for path in (*folder.glob('.fm1-*.tmp'),folder/'result.zip',folder/'summary.json',folder/'summary.tmp'):
  try:path.unlink(missing_ok=True)
  except OSError:pass # The metadata state independently prevents downloads.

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
 if WINDOWS:
  try:
   handle=win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION|win32con.PROCESS_VM_READ,False,pid)
   try:return win32process.GetProcessMemoryInfo(handle)['WorkingSetSize']
   finally:handle.Close()
  except pywintypes.error:return None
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
 if WINDOWS:
  try:memory=win32api.GlobalMemoryStatusEx()
  except pywintypes.error:memory={}
  return {'ram_total_bytes':memory.get('TotalPhys'),'ram_available_bytes':memory.get('AvailPhys'),
          'swap_total_bytes':None,'swap_libre_bytes':None,'cache_bytes':None,'temperature_c':None,
          'load_1m':None,'cpu_utilizacion_porcentaje':None,'disk_free_bytes':shutil.disk_usage(root).free,
          'cgroup_v2':None,'rss_servidor_bytes':process_rss(os.getpid()),'throttling':None}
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
 def __init__(self,root,engines,*,max_bytes=100*1024*1024,ram_limit=DEFAULT_RAM_LIMIT,min_available=512*1024*1024,min_disk=1024*1024*1024,max_temp_c=80,python=sys.executable):
  self.root=job_root(root)
  if not isinstance(engines,dict) or any(name not in ('basic-pitch','dettato') or not isinstance(cfg,dict) or not isinstance(cfg.get('model'),str) or not isinstance(cfg.get('sha256'),str) or len(cfg['sha256'])!=64 or any(c not in '0123456789abcdef' for c in cfg['sha256']) for name,cfg in engines.items()):raise ValueError('invalid engine configuration')
  if any(cfg.get('device','cpu') not in (('cpu','cuda') if name=='dettato' else ('cpu',)) for name,cfg in engines.items()):
   raise ValueError('dispositivo no admitido por el motor')
  if type(ram_limit) is not int or ram_limit<=0:raise ValueError('el límite de memoria debe ser un entero positivo')
  self.lock_file=lock_jobs(self.root)
  self.engines=engines;self.max_bytes=max_bytes;self.ram_limit=ram_limit;self.min_available=min_available;self.min_disk=min_disk;self.max_temp_c=max_temp_c;self.python=python
  self.lock=threading.RLock();self.items={};self.processes={};self.verified_engines={};self.reserved_bytes=0;self.queue=queue.Queue(maxsize=10)
  for folder in self.root.iterdir():
   jid=folder.name
   if len(jid)!=32 or any(c not in '0123456789abcdef' for c in jid):continue
   try:
    require_private(folder,directory=True)
    meta=require_private(folder/'meta.json')
    data=json.loads(meta.read_text(encoding='utf-8'))
    if not isinstance(data,dict) or data.get('id')!=jid:continue
    if data.get('state') not in TERMINAL:
     data.update(state='interrupted',finished=time.time(),stage=None,error='servicio reiniciado durante el trabajo')
     self._save(jid,data)
    if data['state']!='completed':discard_outputs(folder)
    self.items[jid]=data
   except (OSError,ValueError,TypeError):continue
  threading.Thread(target=self._worker,daemon=True).start()
 def _save(self,jid,data):
  write_metadata(self.root/jid/'meta.json',json.dumps(data,ensure_ascii=False))
 def _set(self,jid,**changes):
  with self.lock:
   data={**self.items[jid],**changes};self._save(jid,data);self.items[jid]=data
 def submit(self,engine,stream,size):
  if engine not in self.engines:raise ValueError('motor no configurado')
  if not 0<size<=self.max_bytes:raise ValueError('tamaño de WAV no permitido')
  health=diagnostics(self.root)
  with self.lock:
   if self.queue.full():raise ValueError('cola llena')
   if health['disk_free_bytes']<self.min_disk+self.reserved_bytes+size*2:raise ValueError('espacio insuficiente')
   self.reserved_bytes+=size*2
  jid=uuid.uuid4().hex;folder=self.root/jid;created=False
  try:
   create_private_directory(folder);created=True
   with (folder/'input.wav').open('xb') as f:
    remaining=size
    while remaining:
     chunk=stream.read(min(65536,remaining))
     if not chunk:raise ValueError('carga incompleta')
     f.write(chunk);remaining-=len(chunk)
   if not WINDOWS:os.chmod(folder/'input.wav',0o600)
   require_private(folder/'input.wav')
   check_wav(folder/'input.wav')
   data={'id':jid,'engine':engine,'device':self.engines[engine].get('device','cpu'),'state':'queued','created':time.time(),'started':None,'finished':None,'error':None}
   with self.lock:
    if self.queue.full():raise ValueError('cola llena')
    self.items[jid]=data;self._save(jid,data);self.queue.put_nowait(jid)
  except Exception:
   if created:
    with self.lock:self.items.pop(jid,None)
    shutil.rmtree(folder)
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
     discard_outputs(self.root/jid)
     if jid in self.items:self._set(jid,state='failed',finished=time.time(),stage=None,error='fallo interno del trabajador')
   finally:self.queue.task_done()
 def _execute(self,jid):
  with ExitStack() as worker:
   with self.lock:
    if self.items.get(jid,{}).get('state')!='queued':return
    health=diagnostics(self.root)
    if health['ram_available_bytes'] is None or health['ram_available_bytes']<self.min_available or health['disk_free_bytes']<self.min_disk or (health['temperature_c'] is not None and health['temperature_c']>=self.max_temp_c):
     self._set(jid,state='failed',finished=time.time(),error='recursos insuficientes o temperatura elevada');return
    engine=self.items[jid]['engine'];cfg=self.engines[engine];model=Path(cfg['model']);expected=cfg['sha256']
    device=self.items[jid]['device']
    if not model.is_file() or digest(model)!=expected:
     self._set(jid,state='failed',finished=time.time(),error='modelo o manifiesto ausente o hash incorrecto');return
    folder=self.root/jid;log=folder/'engine.log';out=folder/'result.zip'
    python=shutil.which(cfg.get('python',self.python))
    if python is None:
     self._set(jid,state='failed',finished=time.time(),error='intérprete no disponible');return
    require_private(folder,directory=True)
    wav=require_private(folder/'input.wav')
    command=[python,str(HERE/'run_engine.py'),str(wav),engine,str(model),expected,str(out),'--device',device]
    env={**os.environ,'HOME':str(folder),'HF_HUB_OFFLINE':'1','PIP_NO_INDEX':'1','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1'}
    if WINDOWS:
     command.extend(('--log',str(log)))
     proc=worker.enter_context(start_worker(command,memory_bytes=self.ram_limit,env=env))
    else:
     proc=worker.enter_context(linux_worker(command,self.ram_limit,log,env))
    self._set(jid,state='analysing',started=time.time(),stage='inferencia y exportación')
    self.processes[jid]=proc
   try:
    resource_failure=None
    while True:
     try:rc=proc.wait(timeout=2);break
     except (subprocess.TimeoutExpired,TimeoutError):
      current=diagnostics(self.root)
      if current['disk_free_bytes']<self.min_disk or (current['temperature_c'] is not None and current['temperature_c']>=self.max_temp_c):
       resource_failure='espacio insuficiente o temperatura elevada durante análisis'
       stop_worker(proc)
       rc=proc.wait();break
   finally:
    with self.lock:
     self.processes.pop(jid,None)
     worker.close()
   with self.lock:
    if self.items[jid]['state']=='cancelling':
     discard_outputs(folder)
     self._set(jid,state='cancelled',finished=time.time(),stage=None);return
    if resource_failure or rc!=0:
     discard_outputs(folder)
     error=resource_failure or 'fallo del motor o exportación; consultar registro local'
     self._set(jid,state='failed',finished=time.time(),stage=None,error=error);return
    try:
     with zipfile.ZipFile(require_private(out)) as archive:
      names=archive.namelist()
      if len(names)!=len(set(names)) or archive.testzip() is not None or not set(ALLOWED_RESULTS).issubset(names):raise ValueError('ZIP incompleto')
     summary=json.loads(require_private(folder/'summary.json').read_text(encoding='utf-8'))
     actual_device='cuda:0' if device=='cuda' else 'cpu'
     if summary.get('motor')!=engine or summary.get('modelo_sha256')!=expected or summary.get('dispositivo')!=actual_device:
      raise ValueError('resumen incompatible con el trabajo')
    except (OSError,ValueError,TypeError,AttributeError,zipfile.BadZipFile):
     discard_outputs(folder)
     self._set(jid,state='failed',finished=time.time(),stage=None,error='fallo de ejecución o validación');return
    self._set(jid,state='completed',finished=time.time(),stage=None,resumen=summary)
    self.verified_engines[engine]=expected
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
   proc=self.processes.get(jid)
   if proc is None:raise ValueError('trabajo finalizando')
   self._set(jid,state='cancelling')
   stop_worker(proc,gentle=True)
   if not WINDOWS:
    def kill():
     with self.lock:
      if self.processes.get(jid) is proc and proc.poll() is None:stop_worker(proc)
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
   credential=self.headers.get('Authorization','').encode('latin-1')
   return private and hmac.compare_digest(credential,('Bearer '+token).encode('ascii'))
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
     try:
      require_private(jobs.root/jid,directory=True)
      path=require_private(jobs.root/jid/'engine.log')
     except (OSError,ValueError):return self._json(404,{'error':'registro no disponible'})
     with path.open('rb') as f:f.seek(0,2);size=f.tell();f.seek(max(0,size-32768));text=f.read().decode('utf-8','replace')
     return self._json(200,{'log':text})
   if len(parts)==5 and parts[:2]==['api','jobs'] and parts[3]=='result' and parts[4] in ALLOWED_RESULTS:
    jid,name=parts[2],parts[4]
    with jobs.lock:
     if jobs.items.get(jid,{}).get('state')!='completed':return self._json(404,{'error':'resultado no disponible'})
     try:
      require_private(jobs.root/jid,directory=True)
      path=require_private(jobs.root/jid/'result.zip')
      archive=zipfile.ZipFile(path)
     except (ValueError,zipfile.BadZipFile):return self._json(400,{'error':'archivo de resultado inseguro'})
     except OSError:return self._json(404,{'error':'resultado no disponible'})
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
 def __init__(self,address,handler,*,max_clients=16,tls=None):
  self._slots=threading.BoundedSemaphore(max_clients);self._tls=tls;super().__init__(address,handler)
 def process_request(self,request,client_address):
  if not self._slots.acquire(blocking=False):self.shutdown_request(request);return
  try:super().process_request(request,client_address)
  except Exception:self._slots.release();raise
 def process_request_thread(self,request,client_address):
  try:
   if self._tls is None:
    super().process_request_thread(request,client_address)
   else:
    request.settimeout(10)
    try:connection=self._tls.wrap_socket(request,server_side=True)
    except OSError:self.shutdown_request(request);return
    with connection:super().process_request_thread(connection,client_address)
  finally:self._slots.release()

def create_server(cfg):
 if not WINDOWS and os.geteuid()==0:raise ValueError('do not run as root')
 bind=require_private_address(cfg.get('bind','127.0.0.1'))
 cert,key=cfg.get('tls_cert'),cfg.get('tls_key')
 if (WINDOWS or not ipaddress.ip_address(bind).is_loopback or cert or key) and not (cert and key):
  raise ValueError('se requieren certificado TLS y clave privada')
 token=require_private(cfg['token_file'],container=True).read_text(encoding='ascii').strip()
 if len(token)<32 or not token.isprintable() or any(char.isspace() for char in token):raise ValueError('token inválido')
 context=None
 if cert:
  private_key=require_private(key,container=True)
  context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
  context.minimum_version=ssl.TLSVersion.TLSv1_2
  context.load_cert_chain(cert,private_key)
 ram_key='windows_job_memory_bytes' if WINDOWS else 'analysis_address_space_bytes'
 jobs=Jobs(cfg['data_dir'],cfg['engines'],max_bytes=cfg.get('max_upload_bytes',100*1024*1024),ram_limit=cfg.get(ram_key,DEFAULT_RAM_LIMIT),min_available=cfg.get('min_available_bytes',512*1024*1024),min_disk=cfg.get('min_disk_bytes',1024*1024*1024),max_temp_c=cfg.get('max_temp_c',80))
 try:return LimitedHTTPServer((bind,cfg.get('port',8765)),make_handler(jobs,token),tls=context)
 except Exception:jobs.lock_file.close();raise

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--config',required=True)
 args=p.parse_args()
 path=require_private(args.config,container=True) if WINDOWS else Path(args.config)
 cfg=json.loads(path.read_text(encoding='utf-8-sig'))
 with create_server(cfg) as server:
  print(f'FM1 listo en {server.server_address[0]}:{server.server_port}',flush=True)
  server.serve_forever()
if __name__=='__main__':main()
