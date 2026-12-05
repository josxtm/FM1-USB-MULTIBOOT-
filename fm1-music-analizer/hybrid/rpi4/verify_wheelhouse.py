"""Verifica que todas las ruedas locales estén cubiertas por el manifiesto SHA-256."""
import hashlib,re,sys
from pathlib import Path

def verify(root):
 root=Path(root)
 if root.is_symlink() or not root.is_dir():raise ValueError('wheelhouse inválido')
 manifest=root/'SHA256SUMS'
 if manifest.is_symlink() or not manifest.is_file():raise ValueError('manifiesto ausente o inseguro')
 expected={}
 for line in manifest.read_text(encoding='ascii').splitlines():
  match=re.fullmatch(r'([a-f0-9]{64}) [ *](?:\./)?([^/\\]+\.whl)',line)
  if not match or match[2] in expected:raise ValueError('entrada de hash inválida o duplicada')
  expected[match[2]]=match[1]
 actual={p.name for p in root.glob('*.whl')}
 if not expected or actual!=set(expected):raise ValueError('ruedas ausentes o no declaradas')
 for name,sha in expected.items():
  p=root/name
  if p.is_symlink() or not p.is_file():raise ValueError('rueda insegura')
  h=hashlib.sha256()
  with p.open('rb') as f:
   for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
  if h.hexdigest()!=sha:raise ValueError('hash de rueda incorrecto: '+name)
 return len(expected)

if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('Uso: verify_wheelhouse.py DIRECTORIO')
 print('Ruedas verificadas:',verify(sys.argv[1]))
