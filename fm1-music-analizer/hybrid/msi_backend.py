"""Local Windows job boundary. No HTTP listener or changes to the Linux service."""
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys

GIB = 1024**3


def windows_memory():
    import win32api
    status = win32api.GlobalMemoryStatusEx()
    return status['TotalPhys'], status['AvailPhys']


@contextmanager
def exclusive(root):
    import msvcrt
    root = Path(root)
    if not root.is_dir() or root.is_symlink() or root.is_junction():
        raise ValueError('existing private work directory required')
    lock = root / '.msi.lock'
    if lock.is_symlink():
        raise ValueError('unsafe lock')
    with lock.open('a+b') as handle:
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            yield
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


def run_local(root, device, model, timeout_ms=300000):
    """Run only the synthetic probe. Assign before first instruction."""
    if sys.platform != 'win32' or device not in ('cpu', 'cuda'):
        raise RuntimeError('Windows CPU/CUDA only')
    import win32job as jobs
    import win32process as process
    import win32event
    import win32api
    import win32con
    root = Path(root).absolute()
    if not 0 < timeout_ms < 0xffffffff:
        raise ValueError('finite timeout required')
    if (root/device).exists():
        raise FileExistsError(root/device)
    script = Path(__file__).with_name('msi_probe.py').resolve()
    cmd = [sys.executable, str(script), device, str(root), str(Path(model).resolve())]
    with exclusive(root):
        job = jobs.CreateJobObject(None, None)
        try:
            kind = jobs.JobObjectExtendedLimitInformation
            limits = jobs.QueryInformationJobObject(job, kind)
            limits['BasicLimitInformation']['LimitFlags'] = (
                jobs.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | jobs.JOB_OBJECT_LIMIT_JOB_MEMORY)
            limits['JobMemoryLimit'] = 10 * GIB
            jobs.SetInformationJobObject(job, kind, limits)
            child, thread, _, _ = process.CreateProcess(
                sys.executable, subprocess.list2cmdline(cmd), None, None, False,
                win32con.CREATE_SUSPENDED, None, str(root), process.STARTUPINFO())
            try:
                try:
                    jobs.AssignProcessToJobObject(job, child)
                except BaseException:
                    win32api.TerminateProcess(child, 1)
                    raise
                process.ResumeThread(thread)
                if win32event.WaitForSingleObject(child, timeout_ms) != win32event.WAIT_OBJECT_0:
                    jobs.TerminateJobObject(job, 1)
                    raise TimeoutError('MSI job')
                if process.GetExitCodeProcess(child) != 0:
                    raise RuntimeError('worker failed')
            finally:
                thread.Close()
                child.Close()
        finally:
            job.Close()


if __name__ == '__main__':
    run_local(*sys.argv[1:])
