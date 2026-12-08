"""Build the portable catalogue from the frozen source extracted from FM1 v1.0."""
import argparse, base64, hashlib, json, re, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_SHA = '4c3e01a94008bbdf25c511e78444eb57340de746e2d5296e0a4dec139af4d521'
HTML_SHA = '0b02995ac9e0918f2268cc9861333f9977d562bdbbd146fface6ecef0acbfedc'
NAT = (0, 2, 4, 5, 7, 9, 11)

def canonical(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode('utf-8')

def interval(token):
    m = re.fullmatch(r'([b#]*)([1-9][0-9]*)', token)
    if not m:
        raise ValueError(f'Invalid interval: {token}')
    acc, degree = m.groups()
    n = int(degree) - 1
    return NAT[n % 7] + 12 * (n // 7) + acc.count('#') - acc.count('b')

def build(html=None):
    raw = zlib.decompress(base64.b64decode((HERE / 'source.zlib.b64').read_text().strip(), validate=True))
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Frozen source hash mismatch')
    source = json.loads(raw)
    if html is not None:
        content = Path(html).read_bytes()
        if hashlib.sha256(content).hexdigest() != HTML_SHA:
            raise ValueError('Original HTML hash mismatch')
        match = re.search(r'^const DATA=(.*);$', content.decode('utf-8'), re.M)
        if not match or json.loads(match.group(1)) != source:
            raise ValueError('Embedded catalogue differs')
    if set(source) != {'chords', 'scales'} or [len(source[k]) for k in ('chords','scales')] != [89,67]:
        raise ValueError('Unexpected source structure')
    result = {'schema_version': 1, 'catalog_version': '1.0.0', 'source_html_sha256': HTML_SHA, 'source_data_sha256': SOURCE_SHA, 'chords': [], 'scales': []}
    for kind in ('chords', 'scales'):
        for i, d in enumerate(source[kind], 1):
            semis = d['semitones']
            if [interval(t) for t in d['formula'].split()] != semis or semis != sorted(set(semis)) or semis[0] != 0:
                raise ValueError(f'Invalid source row {kind}:{i}')
            result[kind].append({'id': f'{kind[:-1]}-{i:03d}', **d, 'pitch_classes': sorted({n % 12 for n in semis})})
    return result

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--html', help='Optional exact original v1.0 HTML for provenance verification')
    p.add_argument('--out', default=str(HERE / 'catalog.json'))
    a = p.parse_args()
    Path(a.out).write_text(json.dumps(build(a.html), ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
