"""Static checks, no execution of USB helpers. Run in the staging root."""
import ast, hashlib, json, pathlib, subprocess, zipfile
from pathlib import Path as P

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

assert __debug__
assert sha(P('orig.zip'))=='4b7aa081b9d9dde8aa0bc4c1313ee16c69176f20a0fe35349c190053c45f9d48'
with zipfile.ZipFile('orig.zip') as z:
    assert z.testzip() is None and len(z.infolist())==85
    for name in z.namelist():
        if not name.endswith('/'):
            assert (P('ref')/name).read_bytes()==z.read(name)
        if name.endswith('.py'):
            ast.parse(z.read(name))
    print('Brick FM ZIP CRC, exact contents, files',len(z.infolist()),'AST',sum(x.endswith('.py') for x in z.namelist()))
root=P('ref/brickfm')
reader=root/'reader'
for name,h in json.loads((reader/'hashes.json').read_text()).items():
    assert sha(reader/'bin'/name)==h
    print(name,h,'static only')
for module,rev in [('m-flasher','874217e6e756a56beee45a18d43da1eece3a6449'),('m-bootloader','f71b87f2ff37ac857344f54b6c887e8ac5827985')]:
    assert subprocess.check_output(['git','-C',module,'rev-parse','HEAD'],text=True).strip()==rev
    assert not subprocess.check_output(['git','-C',module,'status','--porcelain'])
    license_file=P(module)/'LICENSE'
    assert 'MIT License' in license_file.read_text()
    assert license_file.read_text().strip()==(reader/('LICENSE-M-'+module.split('-')[1].capitalize())).read_text().strip()
    print(module,rev,'MIT',sha(license_file))
for name in 'boards formats firmware scsi jl usb'.split():
    f=P('src')/(name+'.rs')
    left,right=P('m-flasher')/f,reader/f
    a,b=left.read_text(),right.read_text()
    state='exact bytes' if sha(left)==sha(right) else 'equal after EOL'
    if a!=b:
        assert name=='firmware' and a.startswith(b) and a[len(b):].startswith('#[test]')
        state=f'{len(a[len(b):].splitlines())} trailing upstream test lines omitted'
    print(name,sha(left),sha(right),state)
for part in 'ab':
    name=f'mflr-loader-{part}.bin'
    h=sha(reader/'data'/name)
    assert h==sha(P('m-flasher/data')/name) and h+'  '+name in P('loader.sums').read_text().splitlines()
    print(name,h,'matches M-Flasher and v3.1 SHA256SUMS')
seen={}
for source in ['releases','mutant','previous']:
    rows=json.loads((root/(source+'.json')).read_text())['entries']
    print(source,len(rows),len({x['sha256'] for x in rows}))
    for r in rows:
        meta=r['size'],r['product']
        assert seen.setdefault(r['sha256'],meta)==meta
print('distinct',len(seen))
for entry in json.loads(P('code/releases.json').read_text()):
    assert seen[entry['sha256']]==(entry['size'],entry['product'])
    x=P('corpus')/entry['asset'].split('/')[-1]
    assert x.stat().st_size==entry['size'] and sha(x)==entry['sha256']
    print(x,sha(x))
