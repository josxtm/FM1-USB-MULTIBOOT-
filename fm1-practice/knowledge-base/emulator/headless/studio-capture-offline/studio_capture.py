"""Offline-only validation of LCD captures. No launcher, service, network or motor API."""
import hashlib
import json
import re
import struct
import zlib

W = H = 240
RGB_BYTES = W * H * 3
PPM_HEAD = b'P6\n240 240\n255\n'
PNG_SIG = b'\x89PNG\r\n\x1a\n'
MAX_PNG = 2_000_000
MAX_FRAMES = 2500
MAX_TEXT = 1_000_000
ENGINE = 'dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
FIRMWARE = 'b0446effb840740a3aa5c386ce004e79334e4f833d48d82a9eb5edbfde92ae67'
HISTORICAL_FILTER = 'bdd5bab9ccb6cd8e27b714f8831ba3e0071e70292d662ec73ae62940ac8a776a'
HEX = re.compile(r'[0-9a-f]{64}\Z')
NAME = re.compile(r'[A-Za-z0-9_-]{1,64}\Z')

class Invalid(ValueError):
    """Rejected data; never an execution/admission decision."""

def need(ok, what):
    if not ok:
        raise Invalid(what)

def digest(raw):
    need(type(raw) is bytes, 'expected bytes')
    return hashlib.sha256(raw).hexdigest()

def check_pin(raw, expected):
    need(type(expected) is str and HEX.fullmatch(expected) is not None, 'missing/invalid external pin')
    need(digest(raw) == expected, 'digest mismatch')

def ppm_rgb(raw):
    need(type(raw) is bytes and len(raw) == len(PPM_HEAD) + RGB_BYTES and raw.startswith(PPM_HEAD), 'invalid native PPM')
    return raw[len(PPM_HEAD):]

def chunk(kind, body):
    return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body) & 0xffffffff)

def png_rgb(rgb):
    need(type(rgb) is bytes and len(rgb) == RGB_BYTES, 'invalid RGB')
    width = W * 3
    scan = b''.join(b'\0' + rgb[i:i+width] for i in range(0, len(rgb), width))
    return PNG_SIG + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(scan)) + chunk(b'IEND', b'')

def decode_png(raw):
    """Only RGB8, 240x240, non-interlaced native PNG; bounded decode, filters 0–4."""
    need(type(raw) is bytes and len(raw) <= MAX_PNG and raw.startswith(PNG_SIG), 'invalid PNG')
    pos = 8; seen_head = False; ended = False; idat = []
    count = 0
    while pos < len(raw):
        need(len(raw) - pos >= 12 and not ended and count < 4096, 'invalid PNG chunk layout')
        count += 1
        n = struct.unpack_from('>I', raw, pos)[0]; k = raw[pos+4:pos+8]
        need(n <= MAX_PNG and pos+12+n <= len(raw), 'invalid chunk length')
        b = raw[pos+8:pos+8+n]; recorded = struct.unpack_from('>I', raw, pos+8+n)[0]
        need(zlib.crc32(k+b) & 0xffffffff == recorded, 'PNG CRC')
        pos += 12+n
        if not seen_head:
            need(k == b'IHDR' and b == struct.pack('>IIBBBBB', W,H,8,2,0,0,0), 'PNG header')
            seen_head = True; continue
        if k == b'IDAT':
            idat.append(b)
        elif k == b'IEND':
            need(n == 0 and bool(idat) and pos == len(raw), 'invalid IEND'); ended = True
        else:
            # Native captures have no required ancillary processing; reject all extra chunks.
            raise Invalid('unsupported PNG chunk')
    need(ended and seen_head, 'incomplete PNG')
    expected = H * (W*3+1)
    try:
        dec = zlib.decompressobj(); scan = dec.decompress(b''.join(idat), expected+1)
    except zlib.error as exc:
        raise Invalid('invalid PNG compression') from exc
    need(len(scan)==expected and dec.eof and not dec.unused_data and not dec.unconsumed_tail, 'PNG decoded length')
    out = bytearray(); prev = bytearray(W*3); stride=W*3+1
    for y in range(H):
        row=bytearray(scan[y*stride+1:(y+1)*stride]); f=scan[y*stride]
        need(f <= 4, 'PNG filter')
        if f:
            for i in range(len(row)):
                a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
                if f==1: pred=a
                elif f==2: pred=b
                elif f==3: pred=(a+b)//2
                else:
                    p=a+b-c; pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
                    pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
                row[i]=(row[i]+pred)&255
        out.extend(row);prev=row
    return bytes(out)

def check_pair(ppm, png, expected_ppm, expected_png):
    check_pin(ppm, expected_ppm); check_pin(png, expected_png)
    rgb=ppm_rgb(ppm);need(rgb==decode_png(png),'PPM/PNG pixel mismatch')
    regenerated=png_rgb(rgb); need(decode_png(regenerated)==rgb,'encoder mismatch')
    return {'rgb_sha256':digest(rgb),'width':W,'height':H,'original_png_sha256':expected_png,'new_png_sha256':digest(regenerated)}

def _pairs(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,'duplicate JSON key');d[k]=v
    return d

def json_object(raw):
    need(type(raw) is bytes and len(raw)<=MAX_TEXT,'JSON size')
    try: value=json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda _: (_ for _ in ()).throw(Invalid('non-finite JSON')))
    except (ValueError,UnicodeError,RecursionError) as exc: raise Invalid('invalid JSON') from exc
    need(type(value) is dict,'object required');return value

def integer(v, lo, hi, label):
    need(type(v) is int and lo<=v<=hi,label);return v

def timeline(raw, duration_ms, expected_frames):
    integer(duration_ms,1,40000,'duration');integer(expected_frames,1,MAX_FRAMES,'frame count')
    need(expected_frames==(duration_ms+15)//16,'duration/frame disagreement')
    need(type(raw) is bytes and len(raw)<=MAX_TEXT,'timeline bytes')
    try: lines=raw.decode('ascii').splitlines()
    except UnicodeError as e: raise Invalid('timeline encoding') from e
    need(len(lines)==expected_frames,'timeline count')
    rows=[];last=None;ref=None;refs={}
    for i,line in enumerate(lines):
        a=line.split('\t');need(len(a)==5,'row fields')
        t=i*16;need(a[0]==str(i) and a[1]==str(t) and t<duration_ms,'timeline order')
        need(HEX.fullmatch(a[3]) and HEX.fullmatch(a[4]),'timeline digest')
        if a[3]!=last: ref=str(i);last=a[3];refs[ref]=(a[3],a[4])
        need(a[2]==ref and refs[ref]==(a[3],a[4]),'timeline reference')
        rows.append((i,t,ref,a[3],a[4]))
    return rows,refs

def marks_from_times(rows, times, duration_ms):
    need(type(times) is dict and len(times)<=512,'marks dictionary')
    out={}
    for name,t in times.items():
        need(type(name) is str and NAME.fullmatch(name) is not None,'mark name')
        integer(t,0,duration_ms-1,'mark out of duration')
        i=t//16;need(i<len(rows),'mark missing frame');out[name]=list(rows[i])
    return out

def validate_record(receipt, raw_timeline, raw_marks, raw_log, pins):
    """Validate historical metadata, never infer host admission or execution proof from receipt."""
    need(type(pins) is dict and set(pins)=={'receipt','timeline','marks','log'},'require external pins for four inputs')
    need(all(type(b) is bytes and len(b)<=MAX_TEXT for b in (receipt,raw_timeline,raw_marks,raw_log)), 'receipt inputs size')
    for n,b in [('receipt',receipt),('timeline',raw_timeline),('marks',raw_marks),('log',raw_log)]:check_pin(b,pins[n])
    m=json_object(receipt); saved=json_object(raw_marks)
    need(len(saved)<=512,'saved marks count')
    need(m.get('engine_sha256')==ENGINE and m.get('firmware_sha256')==FIRMWARE,'profile mismatch')
    need(m.get('filter_sha256')==HISTORICAL_FILTER,'historical filter identity mismatch')
    integer(m.get('exit'),0,0,'unsuccessful exit')
    need(m.get('log_sha256')==digest(raw_log),'log pin mismatch')
    need(type(m.get('name')) is str and NAME.fullmatch(m['name']) is not None,'run id')
    rows,refs=timeline(raw_timeline,m.get('duration'),m.get('frames'))
    integer(m.get('unique_frames'),1,MAX_FRAMES,'transition count');need(m['unique_frames']==len(refs),'transition count mismatch')
    expected=marks_from_times(rows,m.get('marks'),m['duration'])
    need(set(expected)<=set(saved),'missing scheduled mark')
    for k,v in expected.items(): need(saved[k]==v,'scheduled mark mismatch')
    supplemental={}
    for k in set(saved)-set(expected):
        need(type(k) is str and NAME.fullmatch(k) is not None,'supplemental label')
        v=saved[k];need(type(v) is list and len(v)==5,'supplemental row')
        i=integer(v[0],0,len(rows)-1,'supplemental index');need(v==list(rows[i]),'supplemental mismatch');supplemental[k]=v
    return {'classification':'INPUT_METADATA_INTEGRITY_ONLY','provenance':'NOT_ATTESTED','live_status':'UNKNOWN','execution_allowed':False,'admission':'NOT_GRANTED','runtime_executed':False,'frames':len(rows),'transitions':len(refs),'unique_ppm_digests':len({r[3] for r in rows}),'scheduled_marks':len(expected),'supplemental_marks':len(supplemental)}, rows, refs

def inspect_panel_events(raw, expected_pin, duration_ms):
    """Validate the *observed* button/key/encoder token subset; no event emission.
    Raw numeric IDs/detents are controller tokens, not certified physical positions.
    Scope intentionally limited to the recorded nav/final envelope.
    """
    integer(duration_ms,1,40000,'duration')
    need(type(raw) is bytes and 0<len(raw)<=65536,'events size');check_pin(raw,expected_pin)
    try: tokens=raw.decode('ascii').split(',')
    except UnicodeError as e:raise Invalid('event encoding') from e
    need(len(tokens)<=1024,'event count');last=-1;held=set();pressed=released=positive=negative=0
    buttons={'HOME','GLO','EDIT','SEQ','REC','FX','ARP','SAVE','OCTDN','PLAY'}
    for token in tokens:
        t,sep,action=token.partition(':');need(sep and re.fullmatch(r'0|[1-9][0-9]{0,4}',t),'event time')
        ts=int(t);need(last<=ts<duration_ms,'event order/window');last=ts
        e=re.fullmatch(r'e([0-5]):(-?[1-6])',action)
        if e:
            if int(e[2])>0:positive+=1
            else:negative+=1
            continue
        release=action.endswith('^');name=action[:-1] if release else action
        need(name in buttons or (re.fullmatch(r'[1-9][0-9]?',name) is not None and 14<=int(name)<=38),'unsupported observed token')
        if release:
            need(name in held,'release without press');held.remove(name);released+=1
        else:
            need(name not in held,'duplicate press');held.add(name);pressed+=1
    need(not held,'unreleased control')
    return {'event_count':len(tokens),'presses':pressed,'releases':released,'positive_detents_events':positive,'negative_detents_events':negative,'scope':'OBSERVED_TOKEN_SUBSET_ONLY','physical_map':'NOT_CERTIFIED','execution_allowed':False}
