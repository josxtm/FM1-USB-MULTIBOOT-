"""One-off private HOST_WASM service acceptance; no deployment or public ingress.
Requires the original runtime manifest, immutable runtime and hash-named objects.
Run as a non-root lab operator with Node 22+ and Linux user/network namespaces.
"""
import argparse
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
import zipfile

MANIFEST_SHA = 'f7a5f3ada5712587304954dc01d2917a929e4e85812127f9bd6ed0f977fae46c'
SOURCE = 'c86e7376dcfc55b1f08a5616231648d2db8c4be0'
PROFILES_TEST = ('workbench-v14', 'sloop-wasm', 'felucca-wasm')


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


# Execute the unchanged dispatcher, with a network gate before every command.
ENTRY = r'''
import json, os, runpy, socket, subprocess, sys
parent, lab = sys.argv[1:3]
if os.readlink('/proc/self/ns/net') == parent or sorted(n for _, n in socket.if_nameindex()) != ['lo']:
    raise RuntimeError('network namespace gate')
for family in ('-4', '-6'):
    if json.loads(subprocess.check_output(['/usr/sbin/ip', family, '-j', 'route', 'show', 'table', 'main'])):
        raise RuntimeError('unexpected network route')
sys.path.insert(0, lab)
sys.argv = [lab+'/lab_dispatch.py', *sys.argv[3:]]
runpy.run_path(sys.argv[0], run_name='__main__')
'''


def main(args):
    need(os.getuid() > 0, 'non-root operator required')
    lab, objects, root = (Path(p).resolve() for p in (args.runtime, args.objects, args.root))
    with zipfile.ZipFile(args.runtime_archive) as z:
        need(z.getinfo('execution-install-manifest.json').file_size <= 65536, 'manifest size')
        raw = z.read('execution-install-manifest.json')
    need(sha(raw) == MANIFEST_SHA, 'manifest external pin')
    doc = json.loads(raw)
    need(doc['source_commit'] == SOURCE and len(doc['files']) == 16, 'runtime identity')

    def verified_code():
        return (not lab.stat().st_mode & 0o222 and
                {p.name for p in lab.iterdir()} == set(doc['files']) and
                all((lab/n).is_file() and not (lab/n).is_symlink() and
                    not (lab/n).stat().st_mode & 0o222 and (lab/n).stat().st_size == v['bytes'] and
                    sha((lab/n).read_bytes()) == v['sha256'] for n, v in doc['files'].items()))
    need(verified_code(), 'immutable runtime inventory')
    need(objects.is_dir() and not objects.stat().st_mode & 0o222, 'immutable object root')
    sys.path.insert(0, str(lab))
    from execution_queue import Queue, PIN
    from execution_admission import Admission, Approval, Denied, parse
    from execution_worker import LocalRuntime, run_one
    from lab_contract import PROFILES, KIT_SHA256, example, plan, canonical
    from lab_wasm_verify import verify_wasm_receipt
    need(len(PROFILES) == 9, 'original registry')
    root.mkdir(mode=0o700, exist_ok=False)
    runs = root/'runs'; runs.mkdir(mode=0o700)
    parent = os.readlink('/proc/self/ns/net')
    node = shutil.which('node')
    need(node is not None, 'Node missing')
    host_path = str(Path(node).resolve().parent)+':/usr/bin:/bin:/usr/sbin'

    class Runtime(LocalRuntime):
        def command(self, args, wasm):
            need(wasm, 'HOST_WASM only')
            cmd = ['/usr/bin/unshare','-Urn','--',sys.executable,'-I','-B','-c',ENTRY,parent,str(lab),*map(str,args)]
            with tempfile.TemporaryFile(dir=runs) as out, tempfile.TemporaryFile(dir=runs) as err:
                p = subprocess.Popen(cmd,cwd=lab,env={'PATH':host_path,'LANG':'C','TZ':'UTC'},
                    stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
                try:
                    p.wait(timeout=100)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,signal.SIGKILL); p.wait(timeout=5); raise
                out.seek(0); data=out.read(1024*1024+1)
                need(0 < len(data) <= 1024*1024, 'worker response bound')
                return p.returncode,json.loads(data)

    runtime = Runtime(lab, objects, runs, PIN, KIT_SHA256, lambda l,p,r:
        l == lab and p == PIN and r['profile'] in PROFILES_TEST and verified_code())
    # The original worker verifies content-addressed, non-writable regular inputs.
    runtime.input(KIT_SHA256)
    for name in PROFILES_TEST:
        runtime.input(PROFILES[name]['engine_sha256'])
    q = Queue(root/'queue.sqlite',plan,{'lab-owner'})
    a,b = socket.socketpair()
    audit=[]; now=int(time.time()); specs={}; approvals={}; results={}
    for i,name in enumerate(PROFILES_TEST):
        req=example(name); req['duration_ms']=1400; req['capabilities']=list(PROFILES[name]['capabilities'])
        req['events']=[dict(at_ms=300,type='note_on',channel=1,note=60,velocity=100),
            dict(at_ms=700,type='note_off',channel=1,note=60,velocity=0),
            dict(at_ms=850,type='button',index=0,down=True),dict(at_ms=950,type='button',index=0,down=False),
            dict(at_ms=1100,type='encoder',index=0,delta=1)]
        for repeat in range(2):
            rid=f'wasm-{i}-{repeat}'
            env=dict(request_id=rid,attempt=1,lab_commit=PIN,expires=now+600,request=req)
            specs[rid]=env
            approvals[('lab-owner',rid,1)]=Approval(parse(canonical(env))[1],now,'approval-'+rid)
    def gate(records=approvals):
        return Admission(q,{os.getuid():'lab-owner'},records,record_admission=audit.append)
    def authorize(job,req):
        e=specs.get(job['request_id'])
        return bool(e and job['consumer']=='lab-owner' and job['lab_commit']==PIN and job['attempt']==1
            and req==e['request'] and job['expires']==e['expires'] and int(time.time())<e['expires'])
    try:
        try: gate({}).submit(a,canonical(next(iter(specs.values()))))
        except Denied: pass
        else: raise RuntimeError('unapproved request admitted')
        for rid,e in specs.items():
            raw=canonical(e)
            need(gate().submit(a,raw)['state']=='pending' and gate().submit(a,raw)['state']=='pending','admission')
            before=set(runs.iterdir())
            need(run_one(q,runtime,authorize)=='verified','actual service execution '+rid)
            proj=gate().status(a,rid,1)
            need(proj['state']=='verified' and gate().submit(a,raw)['state']=='verified','terminal duplicate')
            new=set(runs.iterdir())-before; need(len(new)==1,'unique run')
            base=next(iter(new)); receipt=(base/'capture/receipt.json').read_bytes(); rec=json.loads(receipt)
            read=json.loads((base/'verification.json').read_bytes()); pin=sha(receipt)
            need(pin==proj['receipt_sha256']==read['receipt_sha256'] and read['status']=='RECEIPT_VERIFIED','receipt')
            need(verify_wasm_receipt(base/'capture',e['request'],expected_receipt_sha256=pin)==read,'external re-read')
            results.setdefault(e['request']['profile'],[]).append({'receipt_sha256':pin,'request_sha256':rec['request_sha256'],
                'capabilities':{k:v['status'] for k,v in rec['capabilities'].items()},
                'artifact_hashes':{k:v['artifact']['sha256'] for k,v in rec['capabilities'].items() if 'artifact' in v}})
            q.close(); q=Queue(root/'queue.sqlite',plan,{'lab-owner'})
            need(gate().status(a,rid,1)==proj,'queue reopen')
        need(run_one(q,runtime,authorize) is None and q.db.execute('select count(*) from jobs').fetchone()[0]==6,'no replay')
        need(all(len(x)==2 and x[0]==x[1] for x in results.values()),'exact repeat')
        print(json.dumps({'status':'PASS_LOCAL_CENTRAL_QUEUE_WORKER_RECEIPT','results':results,'real_runs':6,
            'queue_reopen':'PASS','duplicate':'NO_NEW_CLAIM','deployment':'NOT_EXECUTED'},sort_keys=True),flush=True)
    finally:
        q.close();a.close();b.close()


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('runtime','runtime-archive','objects','root'):
        parser.add_argument('--'+arg,required=True)
    main(parser.parse_args())
