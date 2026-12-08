"""Pure Python consumer; no audio, MIDI, UI, network or firmware access."""
import json
from pathlib import Path

def _int(n, lo, hi):
    if type(n) is not int or not lo <= n <= hi:
        raise ValueError(f'Expected integer {lo}..{hi}')
    return n

def pitch_classes(notes):
    return sorted({_int(n, -9007199254740991, 9007199254740991) % 12 for n in notes})

def load(path=None):
    return json.loads(Path(path or Path(__file__).with_name('catalog.json')).read_text(encoding='utf-8'))

def transpose(entry, root):
    root = _int(root, 0, 11)
    return pitch_classes(root + n for n in entry['semitones'])

def voicing(entry, root, inversion=0, base=60, close_scale=False):
    root = _int(root, 0, 11)
    base = _int(base, 0, 127)
    inversion = _int(inversion, 0, len(entry['semitones'])-1)
    if base % 12 or (close_scale and (not entry['id'].startswith('scale-') or inversion)):
        raise ValueError('Base must be C; scale closure only in root position')
    notes = [base+root+n for n in entry['semitones']]
    for _ in range(inversion):
        x = notes.pop(0)+12
        while x <= notes[-1]:
            x += 12
        notes.append(x)
    if close_scale:
        notes.append(base+root+12)
    return [_int(n,0,127) for n in notes]

def recognize(catalog, notes, kind='chords', mode='exact'):
    if kind not in ('chords','scales') or mode not in ('exact','contains'):
        raise ValueError('Unknown kind or mode')
    selected = set(pitch_classes(notes))
    if not selected:
        return []
    out = []
    for entry in catalog[kind]:
        for root in range(12):
            pcs = set(transpose(entry,root))
            if selected <= pcs and (mode == 'contains' or selected == pcs):
                out.append({'id':entry['id'],'root':root,'missing':len(pcs-selected)})
    return sorted(out, key=lambda x:(x['missing'],x['root'],x['id']))
