"""Verified immutable GitHub commit snapshots. No git metadata invented."""
import sys,tarfile,hashlib
from pathlib import Path
pins=[("b124f70345d712bead5c0c2393acb2dc583511de","c197d6d811c23b3df0446e91abffba1091caf282e026156d19ace8ba2fc83f3e"),("b15f5e39c01a7ada306d959e5129620b145fb8b4","bc605cc0cee75126ab22443a4b4eb3d2b69d0bdc3caf07450659a11798fcb4a1")]
for i,(rev,pin) in enumerate(pins):
 archive,root=map(Path,sys.argv[1+i*2:3+i*2])
 assert hashlib.sha256(archive.read_bytes()).hexdigest()==pin
 expected=set()
 with tarfile.open(archive) as z:
  for m in z.getmembers():
   if "/" not in m.name:continue
   rel=Path(m.name.split("/",1)[1]);assert not rel.is_absolute() and ".." not in rel.parts
   if m.isfile():
    p=root/rel;assert p.is_file() and not p.is_symlink() and p.read_bytes()==z.extractfile(m).read(),rel
    expected.add(str(rel))
   elif m.issym():
    assert (root/rel).is_symlink() and (root/rel).readlink()==Path(m.linkname),rel
    expected.add(str(rel))
 actual={str(x.relative_to(root)) for x in root.rglob("*") if x.is_file() or x.is_symlink()}
 assert actual==expected,(len(actual),len(expected),list(actual-expected)[:4])
 print("PASS archived dependency",rev,pin,len(expected),"files")
