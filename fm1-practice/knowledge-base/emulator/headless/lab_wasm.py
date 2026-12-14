"""Private, bounded WASM dispatch. Acquisition is outside the runtime."""
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import stat
import subprocess
import zipfile

from lab_contract import KIT_SHA256, canonical, unique_pairs

KIT_ENTRY_SHA256 = '298a2901a776b4b847926e151d7dcbd8bad19d572a503e0ffb9cb9ba36357184'
WORKER = Path(__file__).with_name('wasm_worker.mjs')
ARTIFACTS = {'lcd.rgb565.native': 'lcd.rgb565le', 'lcd.frame': 'lcd.rgb565le',
             'audio.tap.f32le': 'tap.stereo.f32le'}
SCOPES = {'lcd.rgb565.native': {'CAPTURE_VERIFIED'}, 'lcd.frame': {'CAPTURE_VERIFIED'},
          'audio.tap.f32le': {'CAPTURE_VERIFIED'}, 'panel.input': {'DISPATCHED', 'NOT_EXERCISED'},
          'midi.virtual.input': {'DISPATCHED', 'NOT_EXERCISED'}, 'flash.roundtrip': {'RESTORE_VERIFIED'},
          'boot.observed': {'OBSERVED'}}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_local(path, maximum, expected=None, size=None):
    path = Path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError('only regular local files accepted')
        if not 0 < info.st_size <= maximum or (size is not None and info.st_size != size):
            raise ValueError('invalid input size')
        with os.fdopen(fd, 'rb', closefd=False) as f:
            data = f.read(maximum+1)
    finally:
        os.close(fd)
    if not data or len(data)>maximum or (size is not None and len(data)!=size):
        raise ValueError('invalid input size')
    if expected is not None and sha(data)!=expected:
        raise ValueError('input digest mismatch')
    return data


def kit_entry(path):
    original = read_local(path, 20146, KIT_SHA256, 20146)
    with zipfile.ZipFile(io.BytesIO(original)) as archive:
        manifest = json.loads(archive.read('MANIFEST.json'), object_pairs_hook=unique_pairs)
        names = archive.namelist()
        if (len(set(names)) != len(names) or set(names) != set(manifest)|{'MANIFEST.json'}
                or archive.testzip() is not None):
            raise ValueError('invalid kit inventory or CRC')
        for name, metadata in manifest.items():
            raw = archive.read(name)
            if metadata != {'bytes': len(raw), 'sha256': sha(raw)}:
                raise ValueError('kit manifest mismatch')
        module = archive.read('headless.mjs')
    if sha(module) != KIT_ENTRY_SHA256:
        raise ValueError('kit module digest mismatch')
    return module


def stage(path, data):
    with path.open('xb') as f:
        f.write(data)
    path.chmod(0o400)


def number(value):
    return type(value) in (float,int) and math.isfinite(value)


def validate_worker(raw, request, out):
    if len(raw)>64*1024:
        raise ValueError('worker receipt too large')
    response=json.loads(raw, object_pairs_hook=unique_pairs)
    for k in ('profile','mode','engine_sha256','subject_sha256'):
        if response.get(k)!=request[k]:
            raise ValueError('worker identity mismatch')
    t=response.get('virtual_ms')
    if not number(t) or not request['duration_ms']<=t<=request['duration_ms']+100:
        raise ValueError('worker clock outside bounded horizon')
    results=response['results']
    if set(results)!=set(request['capabilities']):
        raise ValueError('worker capability mismatch')
    for cap, r in results.items():
        if r.get('status') not in SCOPES[cap]:
            raise ValueError('worker capability status mismatch')
        if cap in ARTIFACTS:
            item=r['artifact']; name=ARTIFACTS[cap]
            if item.get('path')!=name:
                raise ValueError('worker artifact path mismatch')
            data=read_local(out/name, 4*1024*1024, item.get('sha256'),item.get('bytes'))
            if sha(data)!=item.get('sha256') or len(data)!=item.get('bytes'):
                raise ValueError('worker artifact hash mismatch')
            if name=='lcd.rgb565le':
                if len(data)!=115200 or (r.get('width'),r.get('height'),r.get('format')) != (240,240,'RGB565LE'):
                    raise ValueError('invalid LCD geometry')
            elif (r.get('channels'),r.get('rate_hz'))!=(2,44100) or type(r.get('frames')) is not int or len(data)!=8*r['frames'] or not number(r.get('peak')):
                raise ValueError('invalid PCM metadata')
            item['path']='artifacts/'+name
        elif cap in ('panel.input','midi.virtual.input'):
            panel = cap=='panel.input'
            expected=[i for i,e in enumerate(request['events']) if (e['type'] in ('button','key','encoder'))==panel]
            if ([x['index'] for x in r['events']]!=expected or bool(expected)!=(r['status']=='DISPATCHED')):
                raise ValueError('worker event receipt mismatch')
            for x in r['events']:
                event=request['events'][x['index']]
                if (x['type'],x['requested_ms']) != (event['type'],event['at_ms']) or not number(x['applied_ms']) or not x['requested_ms']<=x['applied_ms']<=t or type(x['has_following_quantum']) is not bool:
                    raise ValueError('worker event timing mismatch')
    expected=set(ARTIFACTS[c] for c in results if c in ARTIFACTS)
    if {p.name for p in out.iterdir()}!=expected:
        raise ValueError('unexpected worker artifacts')
    return response


def wasm_dispatch(p, root, engine, subject, kit, *, trusted_lab):
    r=p['request']
    result={k:p[k] for k in ('schema','profile','mode','request_sha256','capabilities')}
    result.update(status='NOT_EXECUTED', isolation='NOT_CERTIFIED',
        limitation='Digital capture only; no physical or cross-tenant claim')
    if not trusted_lab:
        return dict(result, reason='trusted single-user lab approval required')
    needs_kit=r['mode']=='HOST_WASM'
    if engine is None or (needs_kit and kit is None) or (not needs_kit and subject is None):
        return dict(result, reason='verified local inputs required')
    if needs_kit and subject is not None:
        return dict(result, reason='APP_WASM uses its engine as subject; no separate FWSC')
    if not needs_kit and kit is not None:
        return dict(result, reason='Pocket requires a FWSC and not the host kit')
    node,limit=shutil.which('node'),shutil.which('prlimit')
    if not node or not limit:
        return dict(result,reason='Node.js and Linux prlimit required')
    root=Path(root).resolve()
    root.mkdir(mode=0o700,parents=True,exist_ok=False)
    receipt=root/'receipt.json'
    inputs=root/'inputs'; inputs.mkdir(mode=0o700)
    out=root/'artifacts'; out.mkdir(mode=0o700)
    try:
        # Keep file paths private and fixed. Read, hash and stage the same bytes.
        stage(inputs/'worker.mjs',read_local(WORKER,128*1024))
        stage(inputs/'engine.wasm',read_local(engine,16*1024*1024,r['engine_sha256']))
        if needs_kit:
            stage(inputs/'kit.mjs',kit_entry(kit))
        else:
            stage(inputs/'subject.fwsc',read_local(subject,16*1024*1024,r['subject_sha256']))
        stage(inputs/'request.json',canonical(r))
        command=[limit,'--as=8589934592','--cpu=30','--fsize=4194304','--nofile=64','--core=0','--',
                 node,'--permission','--disable-wasm-trap-handler','--max-old-space-size=256',
                 '--allow-fs-read='+str(inputs),'--allow-fs-write='+str(out),
                 str(inputs/'worker.mjs'),str(inputs),str(out)]
        run=subprocess.run(command,cwd=root,env={'LANG':'C','TZ':'UTC'},stdin=subprocess.DEVNULL,
                           capture_output=True,timeout=40,check=True)
        verified=validate_worker(run.stdout,r,out)
        result.update(status='CAPTURE_VERIFIED',capabilities=verified['results'],virtual_ms=verified['virtual_ms'],
                      timing=verified['timing'], memory_bytes=verified['memory_bytes'],
                      engine_sha256=r['engine_sha256'],subject_sha256=r['subject_sha256'])
        if needs_kit:result['kit_sha256']=KIT_SHA256
    except subprocess.CalledProcessError as e:
        # Full paths and raw stderr are for private local debugging, not in the receipt.
        detail=e.stderr.decode(errors='replace') if e.stderr else ''
        message=next((x for x in detail.splitlines() if x.startswith(('Error:', 'RangeError:', 'SyntaxError:', 'TypeError:'))),'')
        result.update(status='ERROR',reason='WASM worker exit '+str(e.returncode),
                      error_hint=message.replace(str(root),'<run>')[:180])
    except subprocess.TimeoutExpired:
        result.update(status='ERROR',reason='WASM worker timeout 40s')
    except (ValueError,OSError,zipfile.BadZipFile,KeyError,TypeError) as e:
        result.update(status='ERROR',reason=type(e).__name__,
                      error_hint=str(e).replace(str(root),'<run>')[:180] if isinstance(e,ValueError) else '')
    finally:
        shutil.rmtree(inputs)
        if result['status']!='CAPTURE_VERIFIED':
            shutil.rmtree(out)
    receipt.write_text(json.dumps(result,indent=2)+'\n')
    receipt.chmod(0o600)
    return result
