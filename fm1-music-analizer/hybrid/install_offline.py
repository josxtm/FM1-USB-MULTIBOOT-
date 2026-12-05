"""Install the pinned ONNX/QA environment from verified local wheels only."""
import argparse,hashlib,os,shutil,subprocess,sys
from pathlib import Path

def verify(wheelhouse,manifest):
 root=Path(wheelhouse);entries={}
 for line in Path(manifest).read_text().splitlines():
  digest,sep,name=line.partition('  ')
  if not sep or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest) or Path(name).name!=name or not name.endswith('.whl') or name in entries:raise ValueError('invalid wheel manifest')
  path=root/name
  if path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('missing or altered wheel: '+name)
  entries[name]=digest
 if not entries or {p.name for p in root.glob('*.whl')}!=set(entries):raise ValueError('wheelhouse differs from manifest')
 return len(entries)

def install(wheelhouse,manifest,destination,model=None,model_sha=None):
 root=Path(__file__).resolve().parent;dest=Path(destination)
 if dest.exists():raise FileExistsError(dest)
 if sys.version_info[:2]!=(3,12):raise ValueError('this wheelhouse requires Python 3.12')
 if sys.platform!='linux' or os.uname().machine!='x86_64':raise ValueError('this wheelhouse requires Linux x86-64')
 count=verify(wheelhouse,manifest)
 if model is not None:
  if not model_sha or hashlib.sha256(Path(model).read_bytes()).hexdigest()!=model_sha:raise ValueError('model SHA mismatch')
 elif model_sha is not None:raise ValueError('model path required')
 dest.parent.mkdir(parents=True,exist_ok=True)
 if shutil.disk_usage(dest.parent).free<1024**3:raise OSError('at least 1 GiB free space required')
 subprocess.run([sys.executable,'-m','venv',str(dest)],check=True)
 python=dest/'bin/python';env={**os.environ,'PYTHONNOUSERSITE':'1','PIP_NO_INDEX':'1'}
 subprocess.run([str(python),'-m','pip','install','--no-index','--find-links',str(Path(wheelhouse).resolve()),'--no-deps','-r',str(root/'requirements-onnx-lock.txt'),'-r',str(root/'requirements-qa-lock.txt'),'basic-pitch==0.4.0','setuptools==80.10.2'],env=env,check=True)
 check=subprocess.run([str(python),'-m','pip','check'],env=env,text=True,capture_output=True)
 print('wheel_count:',count,'pip_check_status:',check.returncode,'pip_check:',check.stdout.strip())
 if check.returncode and check.stdout.strip()!='basic-pitch 0.4.0 requires tensorflow, which is not installed.':raise RuntimeError('unexpected dependency conflicts; see pip check output')
 print('Basic Pitch ONNX installation omits declared TensorFlow dependency; do not treat pip check failure as PASS.')
 print('Rollback: remove only the newly created environment:',dest)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wheelhouse',required=True);p.add_argument('--manifest',required=True);p.add_argument('--venv',required=True);p.add_argument('--model');p.add_argument('--model-sha');a=p.parse_args();install(a.wheelhouse,a.manifest,a.venv,a.model,a.model_sha)
