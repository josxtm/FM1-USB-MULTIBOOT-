"""Static ELF checks, including load segment alignment. No Android execution."""
import subprocess
import sys
import re
from pathlib import Path
from evidence import require, digest

for arg in sys.argv[1:]:
    path = Path(arg)
    elf = subprocess.check_output(["readelf", "-W", "-hldV", path], text=True)
    require("AArch64" in elf and "ELF64" in elf and "little endian" in elf, "ELF")
    loads = [s for s in elf.splitlines() if s.lstrip().startswith("LOAD ")]
    require(loads and all("RWE" not in s and int(s.split()[-1], 0) >= 16384
                          and (int(s.split()[1], 0)-int(s.split()[2], 0))%16384 == 0
                          for s in loads), "W+X or alignment")
    require(re.search(r"GNU_STACK\s+.*\sRW\s+", elf), "stack")
    android = "android" in arg
    require(("GLIBC_" in elf) != android, "libc")
    if path.suffix != ".so":
        require(("/system/bin/linker64" if android else "/lib/ld-linux-aarch64.so.1") in elf, "interpreter")
    print(path, digest(path.read_bytes()), path.stat().st_size)
    for line in elf.splitlines():
        if line in loads or any(x in line for x in ["program interpreter", "NEEDED", "GNU_STACK", "Machine:", "Type:"]):
            print(line)
    if not android:
        print("GLIBC max", max(tuple(map(int, x.split("."))) for x in re.findall(r"GLIBC_([0-9.]+)", elf)))
