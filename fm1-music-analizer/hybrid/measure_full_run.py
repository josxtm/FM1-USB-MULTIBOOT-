"""Ejecuta un motor sobre WAV completo y registra recursos; no puntúa precisión musical."""
import argparse,json,os,resource,subprocess,sys,time
from pathlib import Path


def process_tree(root):
 seen=set();todo=[root]
 while todo:
  pid=todo.pop()
  if pid in seen:continue
  seen.add(pid)
  try:
   for task in Path('/proc',str(pid),'task').iterdir():
    try:todo.extend(int(x) for x in (task/'children').read_text().split())
    except (OSError,ValueError):pass
  except OSError:pass
 return seen


def sample(pid):
 totals={'rss':0,'pss':0,'virtual':0};counts={'rss':0,'pss':0,'virtual':0};tree=process_tree(pid)
 for child in tree:
  try:
   for line in Path('/proc',str(child),'status').read_text().splitlines():
    for prefix,key in (('VmRSS:','rss'),('VmSize:','virtual')):
     if line.startswith(prefix):totals[key]+=int(line.split()[1])*1024;counts[key]+=1
   for line in Path('/proc',str(child),'smaps_rollup').read_text().splitlines():
    if line.startswith('Pss:'):totals['pss']+=int(line.split()[1])*1024;counts['pss']+=1;break
  except (OSError,ValueError):pass
 return {'processes_observed':len(tree),**{key:totals[key] if counts[key] else None for key in totals}}


def run(python,wav,engine,model,sha,output,log,report):
 output,log,report=map(Path,(output,log,report))
 if any(p.exists() or p.is_symlink() for p in (output,log,report)):raise FileExistsError('destino existente')
 cmd=[python,str(Path(__file__).with_name('pipeline.py')),str(wav),'--engine',engine,'--model',str(model),'--sha256',sha,'--out',str(output)]
 env={**os.environ,'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','HF_HUB_OFFLINE':'1'}
 start=time.monotonic();peaks={'rss':0,'pss':0,'virtual':0,'processes_observed':0};samples=0
 with log.open('x') as out:
  proc=subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT,env=env)
  while proc.poll() is None:
   s=sample(proc.pid);samples+=1
   for key in peaks:
    if s[key] is not None:peaks[key]=max(peaks[key],s[key])
   time.sleep(.5)
  rc=proc.wait()
 usage=resource.getrusage(resource.RUSAGE_CHILDREN)
 data={'engine':engine,'exit_code':rc,'wall_seconds':time.monotonic()-start,'cpu_user_seconds':usage.ru_utime,'cpu_system_seconds':usage.ru_stime,'sample_interval_seconds':.5,'samples':samples,'max_sampled_tree_rss_bytes':peaks['rss'] or None,'max_sampled_tree_pss_bytes':peaks['pss'] or None,'max_sampled_tree_virtual_bytes':peaks['virtual'] or None,'max_sampled_processes':peaks['processes_observed'],'max_child_rss_kib':usage.ru_maxrss,'scope':'muestreo de árbol, no máximo exacto ni memoria de cgroup; sin precisión musical'}
 with report.open('x') as f:json.dump(data,f,indent=2,allow_nan=False);f.write('\n')
 if rc:raise SystemExit(rc)
 return data

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--python',required=True);p.add_argument('--wav',required=True);p.add_argument('--engine',choices=('basic-pitch','dettato'),required=True);p.add_argument('--model',required=True);p.add_argument('--sha256',required=True);p.add_argument('--out',required=True);p.add_argument('--log',required=True);p.add_argument('--report',required=True);a=p.parse_args();print(json.dumps(run(a.python,a.wav,a.engine,a.model,a.sha256,a.out,a.log,a.report),indent=2))
