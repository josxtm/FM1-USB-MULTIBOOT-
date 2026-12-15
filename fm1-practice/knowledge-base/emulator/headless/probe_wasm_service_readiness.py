"""Fixed one-off WASM service probe; no private data, listener or public captures."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

BASE = 'https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/'
DIR = 'fm1-practice/knowledge-base/emulator/headless/'
MANIFEST = '8ddaec49ab615c72578ae74770f0e79f5d1acab1'
MANIFEST_SHA = 'f7a5f3ada5712587304954dc01d2917a929e4e85812127f9bd6ed0f977fae46c'
ORIGIN = 'https://raw.githubusercontent.com/sabliran/sloop-web-emu/bbfd8e5b3bfc452520f61afb0d94e2fdfe93fd9d/docs/'
SOURCES = {'sloop-wasm': ('sloop.wasm', 1037422), 'felucca-wasm': ('felucca.wasm', 982652)}

def need(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def get(url, size, pin, exact=True):
    with urllib.request.urlopen(url, timeout=30) as f:
        need(f.geturl().startswith('https://'), 'HTTPS required')
        data = f.read(size+1)
    need(0 < len(data) <= size and (not exact or len(data)==size), 'size mismatch')
    need(sha(data)==pin, 'digest mismatch')
    return data

# Trusted one-off host adapter: no change to central dispatcher or worker.
# Check the actual namespace both at execution and readback, not a synthetic claim.
ENTRY = r'''
import json, os, runpy, socket, subprocess, sys
parent, lab = sys.argv[1:3]
if os.readlink('/proc/self/ns/net') == parent or sorted(n for _,n in socket.if_nameindex()) != ['lo']:
    raise RuntimeError('network namespace gate')
for family in ('-4', '-6'):
    if json.loads(subprocess.check_output(['/usr/sbin/ip', family, '-j', 'route', 'show', 'table', 'main'])):
        raise RuntimeError('unexpected network route')
sys.path.insert(0, lab)
sys.argv = [lab+'/lab_dispatch.py', *sys.argv[3:]]
runpy.run_path(sys.argv[0], run_name='__main__')
'''

def main(pilot):
    need(os.environ.get('GITHUB_ACTIONS')=='true' and
         os.environ.get('GITHUB_REPOSITORY')=='josxtm/FM1-USB-MULTIBOOT-' and
         os.environ.get('GITHUB_REF')=='refs/heads/test/fm1-f01-upstream-profiles'
         and os.getuid()>0, 'test-only scope')
    pilot = Path(pilot).resolve()
    root = pilot/'wasm-service'; root.mkdir(mode=0o700)
    code = pilot/'code'
    doc = json.loads(get(BASE+MANIFEST+'/'+DIR+'execution-install-manifest.json',65536,MANIFEST_SHA,False))
    need(doc['source_commit']=='c86e7376dcfc55b1f08a5616231648d2db8c4be0' and len(doc['files'])==16,'inventory identity')
    def verified_code():
        return ({p.name for p in code.iterdir()}==set(doc['files']) and
                all((code/n).is_file() and not (code/n).is_symlink() and
                    (code/n).stat().st_size==v['bytes'] and
                    sha((code/n).read_bytes())==v['sha256'] for n,v in doc['files'].items()))
    need(verified_code(),'runtime inventory')
    for p in code.iterdir():
        p.chmod(0o400)
    code.chmod(0o500)
    sys.path.insert(0,str(code))
    from lab_contract import PROFILES, KIT_SHA256, example, plan, canonical
    from execution_queue import Queue, PIN
    from execution_admission import Admission, Approval, Denied, parse
    from execution_worker import LocalRuntime, run_one
    need(len(PROFILES)==9,'original profile set')
    objects=root/'objects'; objects.mkdir(mode=0o700)
    runs=root/'runs'; runs.mkdir(mode=0o700)
    def stage(pin,data):
        need(sha(data)==pin,'object identity')
        p=objects/pin
        with p.open('xb') as f: f.write(data)
        p.chmod(0o400)
    spec=PROFILES['pocket-v15']
    stage(spec['engine_sha256'],(pilot/'pocket.wasm').read_bytes())
    stage(spec['subject_sha256'],(pilot/'v15.fwsc').read_bytes())
    for name,(filename,size) in SOURCES.items():
        pin=PROFILES[name]['engine_sha256']
        data=get(ORIGIN+filename,size,pin)
        need(data.startswith(b'\x00asm\x01\x00\x00\x00'),'WASM v1 magic')
        stage(pin,data)
    need(not (objects/KIT_SHA256).exists(),'test requires absent kit')
    node=shutil.which('node')
    need(node is not None,'Node missing')
    node_dir=str(Path(node).resolve().parent)
    host_path=node_dir+':/usr/bin:/bin:/usr/sbin:/usr/local/bin'
    parent=os.readlink('/proc/self/ns/net')
    bridge=root/'bridge.py';bridge.write_text(ENTRY);bridge.chmod(0o400)
    launches=[]
    class Runtime(LocalRuntime):
        def command(self,args,wasm):
            need(wasm,'WASM-only probe')
            launches.append('verify' if '--verify-only' in args else 'execute')
            cmd=['/usr/bin/unshare','-Urn','--',sys.executable,'-I','-B',str(bridge),parent,str(code),*map(str,args)]
            with tempfile.TemporaryFile(dir=runs) as out,tempfile.TemporaryFile(dir=runs) as err:
                proc=subprocess.Popen(cmd,cwd=code,env={'PATH':host_path,'LANG':'C','TZ':'UTC'},
                    stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
                try: proc.wait(timeout=100)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=5);raise
                out.seek(0);raw=out.read(1024*1024+1)
                need(len(raw)<=1024*1024,'response bound')
                if not raw:
                    raise RuntimeError('isolated worker returned no receipt')
                return proc.returncode,json.loads(raw)
    runtime=Runtime(code,objects,runs,PIN,KIT_SHA256,lambda lab,pin,req:
        lab==code and pin==PIN and req['profile'] in {'pocket-v15','workbench-v14','sloop-wasm','felucca-wasm'} and verified_code())
    now=int(time.time())
    consumer='lab-owner'
    path=root/'queue.sqlite'
    queue=Queue(path,plan,{consumer})
    a,b=socket.socketpair()
    audit=[]
    approved={}
    cases={}
    for i,name in enumerate(('sloop-wasm','felucca-wasm','workbench-v14','pocket-v15')):
        req=example(name)
        if name=='pocket-v15':
            req['capabilities']=list(PROFILES[name]['capabilities'])
            req['events']=[{'at_ms':1000,'type':'note_on','channel':1,'note':60,'velocity':100},
                           {'at_ms':1800,'type':'note_off','channel':1,'note':60,'velocity':0}]
        e=dict(request_id='wasm-'+str(i),attempt=1,lab_commit=PIN,expires=now+600,request=req)
        cases[name]=e
        approved[(consumer,e['request_id'],1)]=Approval(parse(canonical(e))[1],now,'approval-'+str(i))
    def gate(records=approved):
        return Admission(queue,{os.getuid():consumer},records,record_admission=audit.append)
    def authorize(job,req):
        return (job['consumer']==consumer and job['lab_commit']==PIN and job['attempt']==1 and
            any(e['request_id']==job['request_id'] and e['request']==req and e['expires']==job['expires']
                for e in cases.values()) and int(time.time())<job['expires'])
    results={}
    try:
        try: gate({}).submit(a,canonical(cases['pocket-v15']))
        except Denied: pass
        else: raise RuntimeError('unapproved request admitted')
        for name,e in cases.items():
            raw=canonical(e)
            need(gate().submit(a,raw)['state']=='pending','admission')
            need(gate().submit(a,raw)['state']=='pending','duplicate')
            state=run_one(queue,runtime,authorize)
            projection=gate().status(a,e['request_id'],1)
            if name!='pocket-v15':
                need(state=='blocked' and projection['receipt_sha256'] is None and not launches
                     and not list(runs.iterdir()),'missing input must fail before worker launch')
                results[name]={'status':'BLOCKED_NOT_EXECUTED','reason':
                    'ORIGINAL_KIT_NOT_STAGED' if name in SOURCES else 'ENGINE_AND_KIT_NOT_STAGED',
                    'engine_verified':name in SOURCES,'worker_launched':False}
                continue
            need(state=='verified' and projection['state']=='verified' and launches==['execute','verify'],'real worker chain')
            pin=projection['receipt_sha256']
            bases=[p for p in runs.iterdir() if (p/'receipt.sha256').is_file() and (p/'receipt.sha256').read_text().strip()==pin]
            need(len(bases)==1,'unique receipt')
            rec=json.loads((bases[0]/'capture'/'receipt.json').read_bytes())
            reread=json.loads((bases[0]/'verification.json').read_bytes())
            need(sha((bases[0]/'capture'/'receipt.json').read_bytes())==pin and reread['receipt_sha256']==pin
                 and reread['status']=='RECEIPT_VERIFIED' and reread['provenance']=='PIN_MATCHED_NOT_SIGNED','receipt identity')
            need(gate().submit(a,raw)['state']=='verified','terminal duplicate')
            results[name]={'status':'CAPTURE_VERIFIED','request_sha256':rec['request_sha256'],'receipt_sha256':pin,
                'capabilities':{k:v['status'] for k,v in rec['capabilities'].items()},
                'independent_readback':reread['status'],'isolated_network':True,'queue_state':'verified'}
        queue.close();queue=Queue(path,plan,{consumer})
        need(gate().status(a,cases['pocket-v15']['request_id'],1)['state']=='verified','queue reopen')
        need(run_one(queue,runtime,authorize) is None and launches==['execute','verify'],'no automatic replay')
        print('FM1_WASM_SERVICE_ACCEPTANCE',json.dumps({'status':'PASS_BOUNDED_WASM_SERVICE_LAB',
            'results':results,'original_profiles':9,'verified_inventory':16,'real_executions':1,
            'missing_input_blocked':3,'duplicate':'NO_NEW_CLAIM','queue_reopen':'PASS',
            'deployment':'NOT_EXECUTED','public_admission':'UNCHANGED'},sort_keys=True),flush=True)
    finally:
        a.close();b.close();queue.close()
        # Restore directory access for the existing disposable runner cleanup.
        code.chmod(0o700)

if __name__=='__main__': main(sys.argv[1])
