"""One-off synthetic host capability probe. No FM1 binaries, secrets or downloads."""
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path


NET = r'''
import json, os, socket, subprocess, sys
parent = sys.argv[1]
if os.readlink('/proc/self/ns/net') == parent:
    raise SystemExit('namespace did not change')
if sorted(name for _, name in socket.if_nameindex()) != ['lo']:
    raise SystemExit('unexpected interfaces')
for family in ('-4', '-6'):
    if json.loads(subprocess.check_output(['/usr/sbin/ip', family, '-j', 'route', 'show', 'table', 'main'])):
        raise SystemExit('unexpected routes')
print('NETWORK_ISOLATED')
'''
NATIVE = NET + r'''
from pathlib import Path
if Path('/dev/snd').exists() or Path('/dev/bus/usb').exists():
    raise SystemExit('physical devices visible')
if not os.statvfs('/inputs/fixture').f_flag & os.ST_RDONLY:
    raise SystemExit('input not read-only')
if Path('/inputs/fixture').read_bytes() != b'FM1 synthetic':
    raise SystemExit('fixture mismatch')
with socket.socket() as listener:
    listener.bind(('127.0.0.1', 0)); listener.listen(1)
    with socket.create_connection(listener.getsockname(), timeout=2) as client:
        with listener.accept()[0] as peer:
            client.sendall(b'FM1')
            if peer.recv(3) != b'FM1': raise SystemExit('loopback mismatch')
Path('/work/result').write_text('OK')
print('NATIVE_SYNTHETIC_PASS')
'''
NODE = r'''
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
const [inputs,out,forbidden]=process.argv.slice(2);
if(readFileSync(join(inputs,'fixture'),'utf8')!=='FM1 synthetic') throw Error('fixture');
let denied=false;
try { readFileSync(forbidden); } catch(e) { denied=e.code==='ERR_ACCESS_DENIED'; }
if(!denied) throw Error('read boundary');
denied=false;
try { writeFileSync(join(inputs,'fixture'),'modified'); } catch(e) { denied=e.code==='ERR_ACCESS_DENIED'; }
if(!denied) throw Error('write boundary');
new WebAssembly.Instance(new WebAssembly.Module(new Uint8Array([0,97,115,109,1,0,0,0])));
writeFileSync(join(out,'result'),'OK'); console.log('WASM_SYNTHETIC_PASS');
'''


def run(cmd, marker, timeout=20):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL, env={'PATH':'/usr/bin:/bin:/usr/sbin:/usr/local/bin','LANG':'C','TZ':'UTC'})
        ok = p.returncode == 0 and marker in p.stdout.splitlines()
        return {'status':'PASS' if ok else 'FAIL','exit':p.returncode,
                'detail':p.stderr.strip().splitlines()[-1][:160] if p.stderr.strip() else ''}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {'status':'BLOCKED','detail':type(e).__name__}


def probe():
    report = {'schema':'fm1.execution.host-probe/v1','platform':platform.system(),
              'arch':platform.machine(),'python':platform.python_version(),
              'checks':{},'firmware_executed':False,'service_certified':False,
              'aggregate_quota':'NOT_TESTED','persistent_storage':'NOT_TESTED',
              'remote_identity':'NOT_TESTED'}
    checks = report['checks']
    if platform.system() != 'Linux':
        report['status']='BLOCKED_PLATFORM'; return report
    parent = os.readlink('/proc/self/ns/net')
    node = shutil.which('node')
    if node:
        report['node'] = subprocess.check_output([node,'--version'],text=True,timeout=5).strip()
    with tempfile.TemporaryDirectory(prefix='fm1-probe-') as tmp:
        root=Path(tmp); inp=root/'inputs'; out=root/'out'; work=root/'work'
        for p in (inp,out,work): p.mkdir(mode=0o700)
        (inp/'fixture').write_bytes(b'FM1 synthetic')
        (inp/'probe.mjs').write_text(NODE)
        (root/'forbidden').write_text('synthetic sibling')
        bwrap=['/usr/bin/bwrap','--unshare-user','--unshare-pid','--unshare-ipc','--unshare-uts','--unshare-net',
               '--die-with-parent','--clearenv','--setenv','LANG','C','--ro-bind','/usr','/usr',
               '--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64',
               '--dev','/dev','--proc','/proc','--tmpfs','/tmp','--bind',str(work),'/work','--chdir','/work',
               '--ro-bind',str(inp/'fixture'),'/inputs/fixture','--','/usr/bin/python3','-B','-c',NATIVE,parent]
        checks['native_sandbox']=run(bwrap,'NATIVE_SYNTHETIC_PASS')
        if checks['native_sandbox']['status']=='PASS' and not (work/'result').is_file():
            checks['native_sandbox']['status']='FAIL'
        checks['wasm_network']=run(['/usr/bin/unshare','-Urn','--','/usr/bin/python3','-B','-c',NET,parent],'NETWORK_ISOLATED')
        if node:
            cmd=['/usr/bin/unshare','-Urn','--','/usr/bin/prlimit','--as=8589934592','--cpu=30','--fsize=4194304','--nofile=64','--core=0','--',
                 node,'--permission','--disable-wasm-trap-handler','--max-old-space-size=256',
                 '--allow-fs-read='+str(inp),'--allow-fs-write='+str(out),str(inp/'probe.mjs'),str(inp),str(out),str(root/'forbidden')]
            checks['wasm_sandbox']=run(cmd,'WASM_SYNTHETIC_PASS')
            if checks['wasm_sandbox']['status']=='PASS' and not (out/'result').is_file(): checks['wasm_sandbox']['status']='FAIL'
        else: checks['wasm_sandbox']={'status':'BLOCKED','detail':'node missing'}
        checks['native_limits']=run(['/usr/bin/prlimit','--as=1073741824','--cpu=40','--fsize=67108864','--nofile=128','--core=0','--','/usr/bin/python3','-c',
                                    'import resource; r=resource; print("LIMITS_PASS" if r.getrlimit(r.RLIMIT_AS)[0]==1073741824 and r.getrlimit(r.RLIMIT_CPU)[0]==40 and r.getrlimit(r.RLIMIT_FSIZE)[0]==67108864 else "FAIL")'],'LIMITS_PASS')
    report['status']='PASS_SYNTHETIC_HOST_PROBE' if all(x['status']=='PASS' for x in checks.values()) else 'BLOCKED_OR_FAILED_HOST_PROBE'
    return report


if __name__ == '__main__':
    result=probe(); print(json.dumps(result,sort_keys=True)); sys.exit(0 if result['status']=='PASS_SYNTHETIC_HOST_PROBE' else 2)
