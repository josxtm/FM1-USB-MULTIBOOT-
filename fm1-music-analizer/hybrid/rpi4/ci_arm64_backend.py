"""Prueba real del servidor con WAV sintético y modelo ONNX local, sin credenciales persistentes."""
import http.client,io,json,sys,tempfile,threading,time,wave,zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path
from server import Jobs,make_handler

model,sha,python=sys.argv[1:]
with tempfile.TemporaryDirectory() as d:
 root=Path(d);buf=io.BytesIO()
 import math,struct
 sr=22050
 with wave.open(buf,'wb') as w:
  w.setparams((1,2,sr,0,'NONE','not compressed'))
  w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(2*math.pi*220*i/sr)) if sr//4<i<sr*5//4 else 0) for i in range(sr*2)))
 token='a'*40
 jobs=Jobs(root/'jobs',{'basic-pitch':{'model':model,'sha256':sha,'python':python}},min_disk=0,min_available=0,max_temp_c=100)
 server=ThreadingHTTPServer(('127.0.0.1',0),make_handler(jobs,token));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 def request(method,path,body=None,headers=None):
  conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
  try:
   conn.request(method,path,body=body,headers=headers or {});response=conn.getresponse();return response.status,response.read()
  finally:conn.close()
 try:
  assert request('GET','/api/jobs')[0]==401
  status,body=request('POST','/api/jobs',buf.getvalue(),{'Authorization':'Bearer '+token,'X-Engine':'basic-pitch','Content-Type':'audio/wav'})
  if status!=201:raise RuntimeError('carga rechazada: '+body.decode())
  jid=json.loads(body)['id'];limit=time.monotonic()+120
  while time.monotonic()<limit:
   state=jobs.items[jid]['state']
   if state in ('completed','failed','cancelled'):break
   time.sleep(.2)
  else:raise TimeoutError('trabajo sin terminar')
  if state!='completed':
   log=(jobs.root/jid/'engine.log').read_text(errors='replace')[-4000:]
   raise RuntimeError('estado '+state+'; '+log)
  lengths={}
  for name in ('events.json','events.csv','events.mid'):
   status,body=request('GET',f'/api/jobs/{jid}/result/{name}',headers={'Authorization':'Bearer '+token})
   if status!=200 or not body:raise ValueError('fallo de descarga '+name)
   lengths[name]=len(body)
  print(json.dumps({'status':'PASS','server':'loopback, no TLS LAN','engine':'Basic Pitch ONNX real','input':'WAV sintético','file_sizes':lengths,'summary':jobs.items[jid].get('resumen')}))
 finally:
  server.shutdown();server.server_close();thread.join()
