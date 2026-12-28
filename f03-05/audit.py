# SPDX-License-Identifier: GPL-3.0-only
"""Read back the original captures independently of the emulator and DSP toolchain."""
import json, hashlib, wave, re
from pathlib import Path
import numpy as np
from PIL import Image
root=Path('evidence')
def load(p): return json.loads(p.read_text())
def read(p):
    s=load(p/'session.json')
    with Image.open(p/'panel.png') as im: im.verify()
    with wave.open(str(p/'audio.wav')) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes())==(44100,2,2,s['frames'])
        pcm=w.readframes(s['frames'])
    assert hashlib.sha256(pcm).hexdigest()==s['sha256_pcm']
    log=(p/'dock.log').read_text()
    assert s['overruns']==0 and re.search(r'\b0 overruns',log) and 'strikes: none' in log
    assert s['usb_clean'] and re.search(r'\b0 of them underruns',(p/'console.log').read_text())
    return np.frombuffer(pcm,'<i2').astype(float).reshape(-1,2),s,log
def cut(x,t):
    start=round(44100*(t-.43))
    i=start+np.where(np.abs(x[start:start+8820,0])>100)[0][0]
    return x[i:i+35280]
def delta(x,y):
    norm=(y**2).mean()
    return min(float(np.sqrt(((x[48:-48]-y[k:k+35184])**2).mean()/norm)) for k in range(97))
dry=read(root/'emu/dry')[0]
tags='fxtrio0 fxtrio1 fxtrio2 fxchorus fxflanger fxdelay fxphaser fxtremolo fxdrive fxcrush freeverb'.split()
rows=[]
for tag in tags:
    d=root/'emu'/tag
    a=load(d/'result.json')
    n=load(root/'native'/(tag+'.json'))
    x,s,l=read(d/'wet')
    y,t,r=read(d/'restart-off')
    assert all('effect ok' in u and 'effect on' in u and a['header']['name'] in u for u in (l,r))
    g=a['target']
    assert any(q[0]==q[1]!=0 and q[2:2+len(g)]==g and q in t['hfx'] and [0]+q[1:] in t['hfx'] for q in s['hfx'])
    ratios=[delta(cut(z,u),cut(dry,u)) for z,u in [(x,1.9),(y,1.9),(y,3.9)]]
    assert np.allclose(ratios,[a[k+'_delta'] for k in ('wet','reboot','off')],atol=1e-10)
    assert min(ratios[:2])>.01 and ratios[2]<.03 and all(a['checks'].values())
    c=n['cases']
    assert {'min','max','mid','impulse','factory','silence','stress','mix0_or_depth0'}<=set(c)
    assert c['silence']['peak']==0 and c['stress']['peak']<=2**20
    assert n['status']==('PASS' if all(n['checks'].values()) else 'FAIL')
    rows.append(dict(id=tag,native=n['status'],emu=a['status'],ratios=ratios,worst=max(s['worst'],t['worst']),cases=len(c)))
    print(tag,rows[-1])
print('Cases',sum(x['cases'] for x in rows))
Path('summary.json').write_text(json.dumps(rows,indent=2))
