"""Prepare Dot's exact Neon replay driver from its public transfer document.

Usage: python prepare_neon_replay.py WORKDIR
WORKDIR must contain the pinned Vibez checkout as src/; runner/ must not exist.
This prepares sources only. It does not claim a render or run inference.
"""
import argparse
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path

DOC=Path(__file__).resolve().parents[1]/'docs'/'NEON-SKYLINE-RENDER-REPRODUCTION.md'
REV='1d2c708ffedfbe03256e1cc9003c57be417cdfcd'
FILES={'Cargo.toml':'89aadcbcaaee8fde0ce5635aa2a6533b09c7f787e7faf890347aad7a622ae44d',
       'src/main.rs':'769ed7d85d65c690852863bd83834ce01de0ce05412546eeb7807a9b0cce537d',
       'Cargo.lock':'022743f6410dd6335d65cfa6500255a2093e157ec9ce473963384b54ebedfd20'}
SOURCE_FILES={'assets/demo.vibez':'6bfb9b3715c311f0d5ae522fe276dc6297b97f996c90dfe6cb290944b9eb7e02',
              'Cargo.lock':'85f83cff8e25bcef361ca866e7a36f9f0238e20468668f041f97abd61994721f'}


def extract_driver(document):
 result={}
 for name,expected in FILES.items():
  pattern=r'^## `runner/'+re.escape(name)+r'`\s+.*?\n```[^\n]*\n(.*?)\n```'
  match=re.search(pattern,document,re.MULTILINE|re.DOTALL)
  if not match:raise ValueError('missing driver block: '+name)
  data=(match.group(1)+'\n').encode('utf-8')
  if hashlib.sha256(data).hexdigest()!=expected:raise ValueError('driver block SHA mismatch: '+name)
  result[name]=data
 return result


def prepare(workdir):
 root=Path(workdir).resolve();src=root/'src';target=root/'runner'
 if target.exists():raise FileExistsError(target)
 head=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip()
 if head!=REV:raise ValueError('unexpected Vibez revision')
 for name,expected in SOURCE_FILES.items():
  if hashlib.sha256((src/name).read_bytes()).hexdigest()!=expected:raise ValueError('source SHA mismatch: '+name)
 files=extract_driver(DOC.read_text(encoding='utf-8'))
 with tempfile.TemporaryDirectory(prefix='.fm1-neon-',dir=root) as tmp:
  stage=Path(tmp)/'runner';stage.mkdir()
  for name,data in files.items():
   path=stage/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
  if target.exists():raise FileExistsError(target)
  stage.rename(target)
 return target


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('workdir');a=p.parse_args();print('Verified driver:',prepare(a.workdir))
if __name__=='__main__':main()
