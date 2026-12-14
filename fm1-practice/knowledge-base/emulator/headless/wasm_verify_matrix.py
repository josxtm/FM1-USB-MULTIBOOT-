"""Real PASS/FAIL matrix. Run in an authorized private worker without routed interfaces."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import errno
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys

from lab_contract import plan
from lab_dispatch import dispatch
from lab_wasm_verify import PCM, sha, verify_wasm_receipt
from test_wasm_integration import LCD, PROFILES_WASM, event, need, scenario

def isolation_probe(parent_ns, root):
    child = os.readlink('/proc/self/ns/net')
    need(bool(parent_ns) and child != parent_ns, 'must run in a separate network namespace')
    interfaces = [l.split(':',1)[0].strip() for l in Path('/proc/net/dev').read_text().splitlines()[2:]]
    route4 = Path('/proc/net/route').read_text().splitlines()[1:]
    route6 = [line.split() for line in Path('/proc/net/ipv6_route').read_text().splitlines()]
    # In a blank namespace Linux reports only reject/unreachable IPv6 entries on lo.
    need(interfaces==['lo'] and not route4 and all(
        len(row)==10 and row[-1]=='lo' and bool(int(row[-2],16)&0x200) for row in route6),
        'unexpected network routing; no WAN probes sent')
    denied_routes = {}
    for family,address in ((socket.AF_INET,('192.0.2.1',9)),(socket.AF_INET6,('2001:db8::1',9,0,0))):
        try:
            with socket.socket(family,socket.SOCK_DGRAM) as s:s.connect(address)
        except OSError as exc:
            need(exc.errno in {errno.ENETUNREACH,errno.EHOSTUNREACH,errno.EAFNOSUPPORT,errno.EPERM,errno.EACCES,errno.EADDRNOTAVAIL},'unexpected network response')
            denied_routes[family.name]=exc.errno
        else:
            raise RuntimeError('namespace accepted a non-loopback route')
    # This is an allowlist probe with our own fixture; it does not touch any private data.
    fixture=root/'permission-probe'
    allowed=fixture/'allowed';allowed.mkdir(mode=0o700,parents=True)
    peer=fixture/'peer';peer.mkdir(mode=0o700)
    sentinel=peer/'sentinel';sentinel.write_text('safe-control')
    script=allowed/'check.cjs'
    script.write_text("""const fs=require('node:fs');const [p,q]=process.argv.slice(2);
let denied=0; for(const f of [()=>fs.readFileSync(p),()=>fs.writeFileSync(q,'test')]){
  try {f();} catch(e) {if(e.code!=='ERR_ACCESS_DENIED')throw e;denied++;}
}
if(denied!==2)process.exit(1);""")
    node=shutil.which('node')
    need(node is not None,'Node unavailable')
    subprocess.run([node,'--permission','--allow-fs-read='+str(allowed),'--allow-fs-write='+str(allowed),
                    str(script),str(sentinel),str(peer/'changed')],check=True,timeout=10,
                   env={'LANG':'C','TZ':'UTC'},stdin=subprocess.DEVNULL,capture_output=True)
    need(sentinel.read_text()=='safe-control' and not (peer/'changed').exists(),'peer fixture changed')
    return {'distinct_network_namespace':True,'interfaces':interfaces,'no_routed_ipv4_ipv6':True,
            'non_loopback_udp_denials':denied_routes,'node_peer_read_write_denied':True,
            'production_tenant_isolation':'NOT_CERTIFIED'}

def matrix(args):
    root=args.root.resolve()
    root.mkdir(mode=0o700,parents=True,exist_ok=False)
    isolation=isolation_probe(args.parent_network_ns,root)
    note=[event(2350,'note_on',channel=1,note=60,velocity=100),event(2700,'note_off',channel=1,note=60,velocity=0)]
    panel=[event(2150,'button',index=2,down=True),event(2220,'button',index=2,down=False),
           event(2300,'encoder',index=0,delta=1)]
    def launch(profile,tag,events):
        r=scenario(profile,events)
        dest=root/(profile+'-'+tag)
        source=getattr(args,profile.replace('-','_'))
        pocket=profile=='pocket-v15'
        produced=dispatch(r,dest,source,args.v15 if pocket else None,kit=None if pocket else args.kit,trusted_lab=True)
        need(produced['status']=='CAPTURE_VERIFIED',(profile,tag,produced.get('reason'),produced.get('error_hint')))
        need(produced['capabilities']['boot.observed']['status']=='OBSERVED',(profile,'boot'))
        pin=sha((dest/'receipt.json').read_bytes())
        reread=verify_wasm_receipt(dest,r,expected_receipt_sha256=pin)
        need(reread['artifact_count']==2 and reread['physical']=='NOT_EXECUTED',(profile,'artifact reread'))
        return r,dest,reread
    details={}
    for profile in PROFILES_WASM:
        _,_,baseline=launch(profile,'baseline',[])
        with ThreadPoolExecutor(4) as pool:
            future=[pool.submit(launch,profile,str(i),panel+note if i==2 else []) for i in range(4)]
            paired=[f.result() for f in future]
        active_r,active_root,active_v=paired[2]
        need(all(paired[i][2]['artifacts']==baseline['artifacts'] for i in (0,1,3)),(profile,'controls changed'))
        need(active_v['artifacts'][PCM]['peak']>baseline['artifacts'][PCM]['peak'],(profile,'MIDI did not affect PCM'))
        # Check an authentic run through the public entry point and independent digest.
        rfile=root/(profile+'-request.json')
        rfile.write_text(json.dumps(active_r))
        cli=subprocess.run([sys.executable,str(Path(__file__).with_name('lab_wasm_verify.py')),str(rfile),
                            '--root',str(active_root),'--receipt-sha256',active_v['receipt_sha256']],
                           capture_output=True,text=True,check=True,timeout=10)
        need(json.loads(cli.stdout)==active_v,(profile,'CLI reread differs'))
        detail={'status':'PASS','mode':active_v['mode'],'request_sha256':active_v['request_sha256'],
                'receipt_sha256':active_v['receipt_sha256'],'artifact_count':2,
                'lcd_sha256':active_v['artifacts'][LCD]['sha256'],'lcd_sha256_control':baseline['artifacts'][LCD]['sha256'],
                'pcm_sha256':active_v['artifacts'][PCM]['sha256'],'pcm_frames':active_v['artifacts'][PCM]['frames'],
                'midi_peak':active_v['artifacts'][PCM]['peak'],'idle_peak':baseline['artifacts'][PCM]['peak'],
                'concurrent_verified_processes':4,'unchanged_concurrent_peers':3,
                'flash':'metadata only in verifier; producer checked exact in-memory restore',
                'usb_or_physical':'NOT_EXECUTED'}
        if profile=='workbench-v14':
            # Faults are injected only into copies, never the canonical run artifacts.
            rogue=root/'tamper-copy';shutil.copytree(active_root,rogue)
            data=rogue/'artifacts'/'lcd.rgb565le'
            raw=data.read_bytes();data.write_bytes(bytes([raw[0]^1])+raw[1:])
            try:verify_wasm_receipt(rogue,active_r,expected_receipt_sha256=active_v['receipt_sha256'])
            except ValueError as exc:need('hash mismatch' in str(exc),'wrong tamper rejection')
            else:raise RuntimeError('mutated authentic artifact accepted')
            raw_kit=args.kit.read_bytes();garbled=root/'bad-kit.zip'
            garbled.write_bytes(bytes([raw_kit[0]^1])+raw_kit[1:])
            not_executed=root/'absent-kit'
            need(dispatch(active_r,not_executed,args.workbench_v14,trusted_lab=True)['status']=='NOT_EXECUTED' and
                 not not_executed.exists(),'absent kit did not fail before execution')
            corrupt=dispatch(active_r,root/'corrupt-kit',args.workbench_v14,kit=garbled,trusted_lab=True)
            need(corrupt['status']=='ERROR' and corrupt.get('error_hint')=='input digest mismatch','corrupt kit not rejected')
            try:plan(dict(active_r, events=[event(2000,'sysex',msg=[])]))
            except ValueError:pass
            else:raise RuntimeError('unsupported event accepted')
        details[profile]=detail
    result={'directive':'EMU-DJAV-004','profiles':details,'worker_controls':isolation,
            'negative':{'authentic_lcd_changed':'REJECTED','kit_missing':'NOT_EXECUTED',
                        'kit_same_size_corrupt':'REJECTED','unsupported_event':'REJECTED'}}
    (root/'verify-matrix.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,required=True)
    cli.add_argument('--parent-network-ns',required=True)
    for name in ('kit','v15',*PROFILES_WASM):
        cli.add_argument('--'+name,type=Path,required=True)
    print(json.dumps(matrix(cli.parse_args()),indent=2))
