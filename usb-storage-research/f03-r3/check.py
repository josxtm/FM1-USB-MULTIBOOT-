"""Drive identical C MSC + FAT transactions against R2 and a native Soc."""
import ctypes as C
import hashlib
import pathlib
import struct
import subprocess
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]/p)
                for p in ('f03-sie','f03-host','f02-r2')]
import fat32_msc_test as f
import sie
from usb_host_fixture import Stick

lib = C.CDLL('/tmp/libbridge.so')
lib.msc_probe.argtypes = [C.POINTER(f.MSC), C.POINTER(f.Xport), C.c_uint8]
lib.fm1_extract_root.argtypes = [C.POINTER(f.MSC), C.c_int, C.c_char_p,
                                C.c_void_p, C.c_size_t, C.POINTER(C.c_uint32)]
image, _ = f.fixture()
sha = lambda b: hashlib.sha256(b).hexdigest()
print('image', len(image), sha(image))
pathlib.Path('medium.img').write_bytes(image)

class Trace(sie.SIE):
    def write(self, a, v):
        super().write(a, v)
        records.append(struct.pack('<III', a, v, self.read(a)) + self.ram)

class Native(sie.SIE):
    def read(self, a):
        return self.mm[a]

    # Only setup/OUT buffers travel into the engine. IN bytes come from Rust.
    def write(self, a, v):
        proc.stdin.write(struct.pack('<II', a, v) + self.ram[:192])
        proc.stdin.flush()
        result = proc.stdout.read(516)
        if len(result) != 516:
            raise RuntimeError('short engine reply')
        self.mm[a] = struct.unpack_from('<I', result)[0]
        self.ram[:] = result[4:]
        records.append(struct.pack('<II', a, v) + result)

def extract(driver):
    global records
    records = []
    sie.SIE = driver
    host = sie.RegisterHost(Stick(image), lib, f)
    data = host.extract(f.NAME, f.DIGEST)
    if data != f.PAYLOAD or host.resets:
        raise RuntimeError('unexpected payload or retry')
    print(driver.__name__, 'TEST.BIN', len(data), sha(data),
          'transactions', len(records), 'trace', sha(b''.join(records)))
    return records

expected = extract(Trace)
with subprocess.Popen([sys.argv[1]], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
    actual = extract(Native)
    proc.stdin.close()
    if proc.wait(timeout=10) or expected != actual:
        raise RuntimeError('native exit or trace mismatch')
pathlib.Path("trace.bin").write_bytes(b"".join(actual))
print('identical normalized MMIO and DMA')
