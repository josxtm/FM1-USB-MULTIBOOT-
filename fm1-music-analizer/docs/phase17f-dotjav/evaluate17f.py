"""One evaluation after the result seal. Publishes counts, never labels or events."""
import argparse
import json
from pathlib import Path
import platform
import re
import mido
import numpy as np
import scipy
import soundfile
from phase17f import sha, fixture, write, KINDS

ACID_REF='2bb7224d54d6795a5dfcc7b9487bdbd7bfc2686099986b7a1b964f5d5d19301d'
FIRST_REF='45c042d5ff3b51f728b369c93107041260a41749569349b10eada9a96a1b72f8'
CASES={
    'acid': ('654072d29d8ddb13bae9d8d3cdef43ca1e7e25b1ff5a9273b72bfe8a513db94c',
             '432e4adf89aaf4567bfe093fcb383c537c0f4a953868769aea17989dc5731d9b'),
    'first-mix': ('c49fae35ce6dfdb80deccbed353e0c3603e1344229efb9ecc190cb183bd585a2',
                  '6bfabda963dde04c7c251566e0ae03fdc0c86d3c10abb22fde57500d02d5254a'),
    'first-grave': ('bfd645f3a1168b32e53b728c2adeda42a6a5353af8534cc7fc491d79b5d571d0',
                    '12feca1100da827445ec8751ea444bf790c9a1742884acdfe9a707d4848c8a51'),
    'first-melodico': ('7c6b88ba0197527d8c29e4c9d27f26414cd125833b9b49511b67d051d7d7a0c7',
                      '067ff22f9c7d1b659ff3d1bcc2112f8de62ebb8fb0394be179bcfa77707df411'),
}
BANDS={'grave':(28,47),'melodico':(48,84)}
TOL=.050+1e-12


def read(path):
    return json.loads(Path(path).read_bytes())


def first_reference(path, band):
    mid=mido.MidiFile(path)
    tempo=[(m.time,m.tempo) for tr in mid.tracks for m in tr if m.type=='set_tempo']
    i,label,count={'grave':(6,'Bass',72),'melodico':(8,'Lead',32)}[band]
    assert mid.ticks_per_beat==96 and tempo==[(0,476190)] and mid.tracks[i].name==label
    tick=0
    active={}
    rows=[]
    for msg in mid.tracks[i]:
        tick+=msg.time
        if msg.type not in ('note_on','note_off'):
            continue
        key=(msg.channel,msg.note)
        if msg.type=='note_on' and msg.velocity:
            assert key not in active
            active[key]=tick
        else:
            rows.append((msg.note, active.pop(key)*476190e-6/96, tick*476190e-6/96))
    assert not active and len(rows)==count
    return sorted(rows,key=lambda x:(x[1],x[0],x[2]))


def maximum(edges, omit=None):
    matched={}
    def add(i,seen):
        for j in edges[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in matched or add(matched[j],seen):
                matched[j]=i
                return True
        return False
    for i in range(len(edges)):
        if i!=omit:
            add(i,set())
    return set(matched.values())


def analyze(ref, rows, complete=False):
    edges=[[j for j,n in enumerate(rows)
            if n['p']==p and abs(n['on']-s)<=TOL
            and (not complete or (n['off'] is not None
                                  and abs(n['off']-e)<=max(.050,.20*(e-s))+1e-12))]
           for p,s,e in ref]
    ids=maximum(edges)
    n=len(ids)
    must={i for i in ids if len(maximum(edges,i))<n}
    absent={i for i,l in enumerate(edges) if not l}
    maybe=set(range(len(ref)))-must-absent
    m={'tp':n,'fp':len(rows)-n,'fn':len(ref)-n,
       'precision':n/len(rows) if rows else None,'sensitivity':n/len(ref) if ref else None,
       'f1':2*n/(len(ref)+len(rows)) if ref or rows else None,
       'identity_ambiguous':len(maybe)}
    return m,must,absent,maybe


def score(case, ref, role, acid=False):
    dur=case['duration']
    lo,hi=BANDS[role]
    a=[n for n in case['stock'] if lo<=n['p']<=hi and 0<=n['on']<n['off']<=dur]
    x=[n for n in case['proposals'] if lo<=n['p']<=hi and 0<=n['on']<dur and n['off'] is None]
    m0,u0,z0,b0=analyze(ref,a)
    m1,u1,z1,b1=analyze(ref,a+x)
    result={'attack_stock':m0,'attack_stock_plus_diagnostic':m1,
            'complete_stock_unchanged':analyze(ref,a,True)[0],
            'diagnostic_attack_hypotheses':len(x),'delta_unmatched':m1['fp']-m0['fp'],
            'certain_gains':len(u1&z0),'stock_certain_now_absent':len(u0&z1),
            'stock_certain_now_ambiguous':len(u0&b1)}
    if acid and role=='grave':
        repeat={i for i,(p,s,e) in enumerate(ref) if i and ref[i-1][0]==p
                and 0<s-ref[i-1][1]<=.120+1e-9 and abs(s-ref[i-1][2])<=.010+1e-9}
        assert len(repeat)==56 and repeat <= z0
        result.update(omitted_retriggers_scope=len(repeat),rescued_retriggers_certain=len(repeat&u1),
                      retrigger_ambiguous=len(repeat&b1),retriggers_still_absent=len(repeat&z1))
    return result


def controls(results):
    assert len(results)==24*len(KINDS)
    d={}
    for kind in KINDS:
        rr={c['fixture']:c['candidates'] for c in results if c['kind']==kind}
        assert set(rr)==set(range(24))
        near=any_alert=total=0
        for i,pred in rr.items():
            _,p,_,t,_=fixture(kind,i)
            near+=any(x['p']==p and abs(x['on']-t)<=TOL for x in pred)
            any_alert+=bool(pred)
            total+=len(pred)
        d[kind]=dict(clips=len(rr),target_window_hit=near,any_alert=any_alert,proposals=total)
    for i in range(24):
        assert np.array_equal(fixture('continuous_gate',i)[0],fixture('gain_modulation',i)[0])
    pairs=[tuple(next(c['candidates'] for c in results if c['kind']==k and c['fixture']==i)
                 for k in ('continuous_gate','gain_modulation')) for i in range(24)]
    assert all(a==b for a,b in pairs)
    return d


def main(opt):
    if sha(opt.seal)!=opt.expected_sha or sha(opt.mechanism)!=read(opt.seal)['mechanism_sha256']:
        raise ValueError('Pre-evaluation seal mismatch: references not opened')
    sealed=read(opt.seal)
    cases=sealed['cases']
    assert set(cases)=={*CASES,'tectonic-native'}
    for key,h in CASES.items():
        assert (cases[key]['wav_sha256'],cases[key]['stock_sha256'])==h
    assert sha(opt.acid_reference)==ACID_REF and sha(opt.first_reference)==FIRST_REF
    acid=read(opt.acid_reference)['roles']
    ctrl=controls(sealed['controls'])
    summaries={}
    for key in CASES:
        for role,(lo,hi) in BANDS.items():
            if key.startswith('first-') and key not in ('first-mix','first-'+role):
                continue
            ref=acid[role] if key=='acid' else first_reference(opt.first_reference,role)
            ref=[row for row in ref if lo<=row[0]<=hi]
            summaries[key+'-'+role]=score(cases[key],ref,role,key=='acid')
    for role,att,full in [('grave',39,29),('melodico',38,30)]:
        row=summaries['acid-'+role]
        assert row['attack_stock']['tp']==att and row['complete_stock_unchanged']['tp']==full
    for key,full in [('first-mix-grave',72),('first-mix-melodico',21),
                     ('first-grave-grave',72),('first-melodico-melodico',32)]:
        assert summaries[key]['complete_stock_unchanged']['tp']==full
    def times(c):
        return {k:c[k] for k in ('seconds_inference','duration','wav_sha256','stock_sha256')}
    peak=int(re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)',Path(opt.resources).read_text())[1])
    passed=(ctrl['reset_gate']['target_window_hit']/24>=.8 and
            all(ctrl[k]['any_alert']/24<=.05 for k in ('sustain','gain_modulation','tremolo_vibrato','echo')))
    native=cases['tectonic-native']
    out={'cut':'312-DOTJAV','decision':'BLOCKED_FOR_SELECTION','confidence':None,'selection':'BLOCKED_FOR_SELECTION',
         'control_gate_passed':passed,'synthetic':ctrl,'counterfactual_bit_exact_pairs':24,
         'benchmarks':summaries,'resources':{'linux_x86_64':platform.machine(),'python':platform.python_version(),
                  'numpy':np.__version__,'scipy':scipy.__version__,'soundfile':soundfile.__version__,
                  'max_rss_kib':peak,'synthetic_cpu_wall_seconds':sealed['seconds_controls'],
                  'cases':{key:times(c) for key,c in cases.items()}},
         'tectonic':{'historic_regression':'BLOCKED_NO_EXACT_HISTORIC_PCM','native_scope':'NO_REFERENCE_DIAGNOSTIC',
                     'native_stock_notes':len(native['stock']),
                     'native_attack_hypotheses':len(native['proposals'])},
         'hashes':{'sealed_capture_sha256':opt.expected_sha,'mechanism_sha256':sha(opt.mechanism),
            'acid_reference_sha256':ACID_REF,'first_reference_sha256':FIRST_REF}}
    write(opt.output,out)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for n in ('seal','expected_sha','mechanism','acid_reference','first_reference','resources','output'):
        a.add_argument(n)
    main(a.parse_args())
