#!/usr/bin/env python3
"""TDL-009-R3: execute only inside an explicitly admitted ephemeral ARM64 job."""
import hashlib,json,os,pathlib,re,resource,subprocess,sys,stat
root=pathlib.Path(sys.argv[1]); work=root/'work'; inputs=root/'inputs'
def require(v,msg):
 if not v:raise RuntimeError(msg)
require(os.getuid()!=0,'nonroot')
cg=pathlib.Path('/sys/fs/cgroup')/pathlib.Path('/proc/self/cgroup').read_text().strip().split('::',1)[1].lstrip('/')
def read(k):return (cg/k).read_text().strip()
require(read('memory.max')=='1073741824' and read('memory.swap.max')=='0' and read('pids.max')=='64','cgroup mem/swap/pids')
q,p=map(int,read('cpu.max').split());require(q==p,'CPU quota')
v=os.statvfs(root);require(v.f_blocks*v.f_frsize==134217728 and v.f_files<=1024,'tmpfs bound')
require(os.sysconf('SC_PAGESIZE') in (4096,16384),'page size')
for p in (inputs,root/'code',*inputs.iterdir(),* (root/'code').iterdir()):require(p.stat().st_uid==0 and not os.access(p,os.W_OK),'root pin protection')
require(os.statvfs('/usr').f_flag&os.ST_RDONLY,'outer frozen /usr');require(os.path.islink('/lib') and os.readlink('/lib')=='usr/lib','loader layout')
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(2*1024*1024,2*1024*1024))
base=['/usr/bin/bwrap','--die-with-parent','--unshare-all','--new-session','--cap-drop','ALL','--ro-bind','/usr','/usr','--symlink','usr/lib','/lib','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--ro-bind',str(inputs),'/inputs','--ro-bind',str(root/'code'),'/code','--bind',str(work),'/work','--chdir','/work','--clearenv','--setenv','PATH','/usr/bin','--setenv','LANG','C','--setenv','FM1_L0_PERF','1','--setenv','FM1_L0_KINDS','BitExt,BitIns,BlockMove,DecBr,StWSp']
def run(name,args,t):
 with (work/name).open('xb') as f:
  r=subprocess.run(base+['--']+args,stdout=f,stderr=subprocess.STDOUT,timeout=t,check=False)
  return r.returncode
neutral=run('neutral.log',['/usr/bin/python3','-I','-S','/code/preflight.py'],30)
require(neutral==0 and 'TDL_NEUTRAL_PASS' in (work/'neutral.log').read_text(),'same-instance neutral gate failed')
print('TDL_H01_H04_PASS',json.dumps({'cpu.max':read('cpu.max'),'memory.max':read('memory.max'),'pids.max':read('pids.max'),'pagesize':os.sysconf('SC_PAGESIZE')},sort_keys=True),flush=True)
# Do not retry failed milestones. No firmware boot, only synthetic instruction data.
probe=run('release.log',['/inputs/tdl_release_probe'],120)
log=(work/'release.log').read_text(errors='replace');m=re.search(r'RELEASE_PROBE cycles=33 restored=33 fd_before=Some\((\d+)\) fd_after=Some\((\d+)\)',log)
require(probe==0 and m and m[1]==m[2],'release probe failure')
print('TDL_RELEASE_PASS',flush=True)
l0=run('l0.log',['/inputs/l0r2','2','120','/inputs/astra-0.1.fwsc','/inputs/fm-kick-0.5.1.fwsc'],300)
(work/'l0-exit.json').write_text(json.dumps({'exit_code':l0})+'\n')
r=subprocess.run(['/usr/bin/python3','-I','-S',str(root/'code'/'validate_l0r2.py'),str(work/'l0.log'),'--exit-code',str(l0)],capture_output=True,timeout=15,check=False)
(work/'validation.json').write_bytes(r.stdout)
require(l0==0 and r.returncode==0,'L0 parity not verified')
print('TDL_L0_PASS',flush=True)
