"""Download pinned Apache-2.0 Dettato weights to a new local directory."""
import argparse, hashlib, json, pathlib, urllib.request
REVISIONS={'dettato':'a0d1e354d282c4ed458b83b287065587979b053e','dettato-evidence':'5633f28ee330a48bc31bdd3f9f98bb1a71206141','dettato-grouper':'5a94cea2329f53228d7bcf1fd6a9f8d9778cc75b','dettato-drums':'97801f2328e32e4c87b12586aa81121f62cacacb'}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('destination'); a=p.parse_args()
    root=pathlib.Path(a.destination); root.mkdir(parents=False,exist_ok=False)
    manifest_path=pathlib.Path(__file__).with_name('DETTATO-MANIFEST.json')
    manifest=json.loads(manifest_path.read_text())
    for path,sha in manifest.items():
        repo,name=path.split('/')
        if repo not in REVISIONS or name not in ('config.json','model.safetensors'): raise ValueError('bad manifest')
        target=root/repo/name; target.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(f'https://huggingface.co/kobimusic/{repo}/resolve/{REVISIONS[repo]}/{name}?download=true') as src, target.open('xb') as dst:
            h=hashlib.sha256()
            for block in iter(lambda:src.read(1024*1024),b''): h.update(block); dst.write(block)
        if h.hexdigest()!=sha: target.unlink(); raise ValueError('download hash mismatch: '+path)
        print(path,sha,flush=True)
    (root/'manifest.json').write_bytes(manifest_path.read_bytes())
    print('manifest sha256',hashlib.sha256(manifest_path.read_bytes()).hexdigest())
if __name__=='__main__': main()
