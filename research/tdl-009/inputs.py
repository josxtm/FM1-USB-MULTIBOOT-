"""Verify the independently acquired original, then unpack into a fresh private workspace."""
import hashlib
import io
from pathlib import Path
import sys
import zipfile

def check(ok):
    if not ok:
        raise ValueError("input mismatch")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(z):
    check(not z.testzip())
    check(len(z.namelist()) == len(set(z.namelist())))
    for name in z.namelist():
        check(not Path(name).is_absolute() and ".." not in Path(name).parts and "\\" not in name)
    for row in z.read("SHA256SUMS").decode().splitlines():
        h, name = row.split("  ", 1)
        check(sha(z.read(name)) == h)
        print(h, name, "OK")

data = Path(sys.argv[1]).read_bytes()
check(sha(data) == "23f2569da88ff17d3adf6fe72aa3cb32a8a3c49b09ab10f62452f8ee3fb5993c")
print(sha(data), len(data))
z = zipfile.ZipFile(io.BytesIO(data))
verify(z)
for name in z.namelist():
    if name.endswith(".zip"):
        member = z.read(name)
        child = zipfile.ZipFile(io.BytesIO(member))
        check(child.testzip() is None)
        if name.startswith("TDL-"):
            verify(child)
            if "--unpack" in sys.argv:
                root = Path("history", name[:7])
                root.mkdir(parents=True)
                child.extractall(root)
        elif "--unpack" in sys.argv:
            Path("ref").mkdir()
            with open("orig.zip", "xb") as f:
                f.write(member)
            child.extractall("ref")
