"""Experimento CPU optativo: buffers Dettato 2.0.1 mapeados; no modifica stock."""
import argparse
import contextlib
import hashlib
import os
import signal
import tempfile
from pathlib import Path

CORE_SHA256 = '7ee9242cfbfec0a016848826239883969091c0f194a17e36c2342a88d6b7cf0a'


@contextlib.contextmanager
def mapped_averages(temp_root):
    """Parche local de proceso; solo sustituye el almacenamiento inicial de los taps."""
    import numpy as np
    import torch
    import dettato.transcriber.core as core
    if hashlib.sha256(Path(core.__file__).read_bytes()).hexdigest() != CORE_SHA256:
        raise RuntimeError('versión de transcriptor no verificada')
    original = core._Average
    old_handler = signal.getsignal(signal.SIGTERM)
    def interrupted(signum, frame):
        raise KeyboardInterrupt('cancelado por SIGTERM')
    signal.signal(signal.SIGTERM, interrupted)
    try:
        with tempfile.TemporaryDirectory(prefix='fm1-dettato-mmap-', dir=temp_root) as tmp:
            class MappedAverage(original):
                def add(self, a, b, g0, k, wt, pr, tp):
                    if self.device.type != 'cpu' or self.host_taps:
                        raise RuntimeError('solo CPU; ruta GPU no admitida')
                    for name in self.taps:
                        if name not in self.buf:
                            shape = (self.T, core.N_KEYS, tp[name].shape[1])
                            length = int(np.prod(shape)) * 2
                            fd, filename = tempfile.mkstemp(prefix='tap-', suffix='.f16', dir=tmp)
                            path = Path(filename)
                            try:
                                os.posix_fallocate(fd, 0, length)
                            finally:
                                os.close(fd)
                            arr = np.memmap(path, mode='r+', dtype=np.float16, shape=shape)
                            self.buf[name] = torch.from_numpy(arr)
                    return super().add(a, b, g0, k, wt, pr, tp)
            core._Average = MappedAverage
            yield Path(tmp)
    finally:
        core._Average = original
        signal.signal(signal.SIGTERM, old_handler)


def main():
    from pipeline import run
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('wav'); p.add_argument('--model', required=True); p.add_argument('--sha256', required=True)
    p.add_argument('--out', required=True); p.add_argument('--temp-root', required=True)
    a = p.parse_args()
    with mapped_averages(a.temp_root):
        run(a.wav, a.model, a.sha256, a.out, engine='dettato')


if __name__ == '__main__':
    main()
