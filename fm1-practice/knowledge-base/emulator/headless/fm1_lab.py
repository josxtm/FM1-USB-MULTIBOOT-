"""Private headless FM1 controller; upstream v0.6.0; no physical MIDI or GUI."""
import base64, hashlib, json, re, subprocess, time, uuid, threading, shutil
from pathlib import Path
import websocket

ENGINE_SHA = '68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0'
LIVE_SHA = 'dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
FELUCCA_SHA = 'fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def preflight(engine):
    if sha(engine) != LIVE_SHA: raise ValueError('engine digest mismatch')
    if Path('/dev/snd').exists() or Path('/dev/bus/usb').exists():
        raise RuntimeError('physical device paths visible: refuse execution')

def environment():
    # No inherited FM1 overrides, display, MIDI mappings or proxy configuration.
    return {'PATH': '/usr/bin:/bin', 'LANG': 'C', 'HOME': '/nonexistent'}

def bounded(args):
    if not Path('/usr/bin/prlimit').is_file(): raise RuntimeError('prlimit required')
    return ['/usr/bin/prlimit','--as=1073741824','--cpu=40','--fsize=67108864','--nofile=128','--core=0','--',*args]

class Session:
    def __init__(self, engine, firmware, expected_sha, root, *, ttl=60, snapshot=None):
        self.engine, self.firmware = Path(engine).resolve(), Path(firmware).resolve()
        preflight(self.engine)
        if sha(self.firmware) != expected_sha: raise ValueError('firmware digest mismatch')
        if self.firmware.suffix != '.fwsc': raise ValueError('expected fwsc')
        self.directory = Path(root).resolve() / uuid.uuid4().hex
        self.directory.mkdir(parents=True, mode=0o700)
        if type(ttl) is not int or not 1<=ttl<=60: raise ValueError('TTL limit')
        self.ttl=ttl
        source=self.firmware
        self.firmware=self.directory/'input.fwsc'
        shutil.copyfile(source,self.firmware); self.firmware.chmod(0o400)
        if sha(self.firmware)!=expected_sha: raise ValueError('firmware copy mismatch')
        if snapshot is not None:
            from managed_lab import restore_snapshot
            restore_snapshot(snapshot,self.directory/'flash.bin',expected_sha)
        self.ws = self.process = self.timer = None
        self.seq = 0
        self.events = []
        self.expected_sha = expected_sha
    def __enter__(self):
        # Upstream --remote 0 announces the chosen port; verify address and use loopback only.
        self.log = (self.directory/'engine.log').open('w+b')
        try:
            self.process = subprocess.Popen(bounded([str(self.engine),'--fwsc',str(self.firmware),'--headless','--remote','0','--host','127.0.0.1','--midi','none','--flash',str(self.directory/'flash.bin')]),cwd=self.directory,env=environment(),stdin=subprocess.DEVNULL,stdout=self.log,stderr=subprocess.STDOUT)
            until = time.monotonic()+10
            while time.monotonic()<until:
                output=(self.directory/'engine.log').read_text(errors='replace')
                match=re.search(r'127\.0\.0\.1:(\d+)',output)
                if match:
                    self.ws=websocket.create_connection('ws://127.0.0.1:'+match[1],timeout=3,http_proxy_host=None)
                    self.timer = threading.Timer(self.ttl, self.expire); self.timer.daemon = True; self.timer.start()
                    return self
                if self.process.poll() is not None: raise RuntimeError(output)
                time.sleep(.05)
            raise TimeoutError('remote endpoint did not appear')
        except BaseException:
            self.close(); raise
    def expire(self):
        if self.process and self.process.poll() is None: self.process.kill()
    def call(self, method, **params):
        if method not in {'getInfo','getEngineState','getLcd','lcdHash','lcdRevision','getLeds','getAudioMetrics','pressButton','turnEncoder','sendMidi','quit'}: raise ValueError('unsupported method')
        if self.seq >= 2048: raise RuntimeError('RPC event quota')
        self.seq += 1
        self.ws.send(json.dumps({'jsonrpc':'2.0','id':self.seq,'method':'FM1.'+method,'params':params}))
        result=json.loads(self.ws.recv())
        if result.get('id')!=self.seq or 'error' in result: raise RuntimeError(result)
        value=result['result']; self.events.append({'id':self.seq,'method':method,'params':params,'result':{k:v for k,v in value.items() if k!='data'}})
        return value
    def lcd(self):
        value=self.call('getLcd'); rgba=base64.b64decode(value['data'],validate=True)
        if (value['w'],value['h'],len(rgba))!=(240,240,240*240*4): raise ValueError('LCD format')
        # Derived RGB565 little-endian, NOT a raw native framebuffer tap.
        rgb565=bytearray()
        for r,g,b,a in zip(rgba[0::4],rgba[1::4],rgba[2::4],rgba[3::4]):
            rgb565.extend(((r>>3)<<11 | (g>>2)<<5 | b>>3).to_bytes(2,'little'))
        (self.directory/'lcd.rgba').write_bytes(rgba); (self.directory/'lcd.derived.rgb565').write_bytes(rgb565)
        return {'rgba_sha256':sha(self.directory/'lcd.rgba'),'derived_rgb565_sha256':sha(self.directory/'lcd.derived.rgb565')}
    def close(self):
        graceful=False
        if self.timer: self.timer.cancel()
        try:
            if self.ws:
                try: self.call('quit'); graceful=True
                except Exception: pass
                self.ws.close()
            if self.process:
                try: self.process.wait(timeout=3)
                except subprocess.TimeoutExpired: self.process.kill(); self.process.wait(); graceful=False
        finally:
            if hasattr(self,'log'): self.log.close()
            (self.directory/'rpc.json').write_text(json.dumps({'firmware_sha256':self.expected_sha,'engine_sha256':sha(self.engine),'exit':self.process.returncode if self.process else None,'graceful':graceful,'events':self.events},indent=2))
    def __exit__(self,*args): self.close()

def shot(engine, firmware, expected_sha, root, duration=2800, usb=False, keys='1000:m903c64,1600:m803c00', usb_events=((2000, bytes.fromhex('903c64')), (2400, bytes.fromhex('803c00'))), interpreter=False):
    engine,firmware=Path(engine).resolve(),Path(firmware).resolve()
    preflight(engine)
    if sha(firmware)!=expected_sha or firmware.suffix!='.fwsc': raise ValueError('invalid firmware')
    if not 100<=duration<=10000: raise ValueError('duration limit')
    directory=Path(root).resolve()/uuid.uuid4().hex; directory.mkdir(parents=True,mode=0o700)
    (directory/'work').mkdir()
    if len(keys)>4096 or not re.fullmatch(r'[0-9A-Za-z,:+@^_-]*',keys): raise ValueError('invalid input script')
    env=environment(); env['FM1_BENCH_KEYS']=keys
    if interpreter: env['FM1_NO_JIT']='1'
    args=[str(engine),'--fwsc',str(firmware),'--shot',str(duration),'--lcd-only','--midi','none','--record',str(directory/'frames')]
    if usb:
        args+=['--usb']
        if len(usb_events)>64 or any(type(t) is not int or not 0<=t<duration or not isinstance(data,bytes) or not 1<=len(data)<=1024 for t,data in usb_events): raise ValueError('invalid USB events')
        env.update(FM1_USB_SEND=';'.join(f'{t}:{data.hex()}' for t,data in usb_events),FM1_USB_TRACE='1',FM1_USB_WAV=str(directory/'usb.raw'))
    with (directory/'engine.log').open('wb') as log:
        try: rc=subprocess.run(bounded(args),cwd=directory,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=30).returncode
        except subprocess.TimeoutExpired: rc='TIMEOUT'
    files={str(p.relative_to(directory)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in directory.rglob('*') if p.is_file()}
    (directory/'manifest.json').write_text(json.dumps({'mode':'FULL_SYSTEM','firmware_sha256':expected_sha,'engine_sha256':sha(engine),'exit':rc,'duration_ms':duration,'usb':usb,'keys':keys,'usb_events':[[t,data.hex()] for t,data in usb_events] if usb else [],'interpreter':interpreter,'files':files},indent=2))
    return directory,rc
