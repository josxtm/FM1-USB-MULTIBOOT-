"""Aísla el trabajador de análisis en un Job Object de Windows."""

import argparse
from contextlib import ExitStack, contextmanager
import subprocess
import sys
import uuid

import win32con
import win32event
import win32job
import win32process


class WindowsWorker:
    def __init__(self, process, job, pid):
        self._process = process
        self._job = job
        self.pid = pid

    def wait(self, timeout=None):
        milliseconds = win32event.INFINITE if timeout is None else round(timeout * 1000)
        if win32event.WaitForSingleObject(self._process, milliseconds) == win32event.WAIT_TIMEOUT:
            raise TimeoutError("El trabajador sigue en ejecución")
        return win32process.GetExitCodeProcess(self._process)

    def terminate(self):
        win32job.TerminateJobObject(self._job, 1)

    def peak_job_memory(self):
        return win32job.QueryInformationJobObject(
            self._job, win32job.JobObjectExtendedLimitInformation,
        )["PeakJobMemoryUsed"]


@contextmanager
def start_worker(command, *, memory_bytes, env=None):
    """Arranca suspendido y asigna el proceso al Job antes de ejecutar código."""
    if memory_bytes <= 0:
        raise ValueError("El límite de memoria debe ser positivo")
    with ExitStack() as handles:
        job = win32job.CreateJobObject(None, f"FM1-worker-{uuid.uuid4()}")
        handles.callback(job.Close)
        info_class = win32job.JobObjectExtendedLimitInformation
        limits = win32job.QueryInformationJobObject(job, info_class)
        limits["BasicLimitInformation"]["LimitFlags"] = (
            win32job.JOB_OBJECT_LIMIT_JOB_MEMORY | win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        )
        limits["JobMemoryLimit"] = memory_bytes
        win32job.SetInformationJobObject(job, info_class, limits)
        process, thread, pid, _ = win32process.CreateProcess(
            command[0], subprocess.list2cmdline(command), None, None, False,
            win32con.CREATE_SUSPENDED | win32con.CREATE_NO_WINDOW,
            env, None, win32process.STARTUPINFO(),
        )
        handles.callback(process.Close)
        try:
            try:
                win32job.AssignProcessToJobObject(job, process)
            except BaseException:
                win32process.TerminateProcess(process, 1)
                raise
            win32process.ResumeThread(thread)
        finally:
            thread.Close()
        yield WindowsWorker(process, job, pid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--memory-bytes", type=int, required=True)
    parser.add_argument("script")
    parser.add_argument("script_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = [sys.executable, args.script, *args.script_args]
    with start_worker(command, memory_bytes=args.memory_bytes) as worker:
        return worker.wait()


if __name__ == "__main__":
    sys.exit(main())
