import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

HYBRID = Path(__file__).resolve().parents[1]
MIB = 1024 ** 2


@unittest.skipUnless(sys.platform == "win32", "Requiere Windows Job Objects")
class WindowsWorkerTests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(HYBRID))
        self.addCleanup(sys.path.remove, str(HYBRID))

    def test_limit_rejects_allocation(self):
        from windows_worker import start_worker

        script = textwrap.dedent("""
            import sys
            try:
                allocation = bytearray(256 * 1024 ** 2)
            except MemoryError:
                sys.exit(23)
        """)
        command = [sys.executable, "-c", script]
        with start_worker(command, memory_bytes=512 * MIB) as worker:
            self.assertEqual(worker.wait(15), 0)
        with start_worker(command, memory_bytes=128 * MIB) as worker:
            self.assertEqual(worker.wait(15), 23)

    def test_explicit_cancellation(self):
        from windows_worker import start_worker

        command = [sys.executable, "-c", "import time; time.sleep(60)"]
        with start_worker(command, memory_bytes=128 * MIB) as worker:
            with self.assertRaises(TimeoutError):
                worker.wait(0.1)
            worker.terminate()
            self.assertEqual(worker.wait(10), 1)

    def test_owner_exit_terminates_descendant(self):
        import win32api
        import win32con
        import win32event

        owner_script = textwrap.dedent("""
            import sys
            sys.path.insert(0, sys.argv[1])
            from windows_worker import start_worker
            with start_worker([sys.executable, "-c", sys.argv[2], sys.argv[3]],
                              memory_bytes=128 * 1024 ** 2) as worker:
                worker.wait()
        """)
        worker_script = textwrap.dedent("""
            import pathlib, subprocess, sys
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
            marker = pathlib.Path(sys.argv[1])
            temporary = marker.with_suffix(".tmp")
            temporary.write_text(str(child.pid), encoding="ascii")
            temporary.replace(marker)
            child.wait()
        """)
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "child.pid"
            command = [sys.executable, "-c", owner_script, str(HYBRID), worker_script, str(marker)]
            with subprocess.Popen(command) as owner:
                try:
                    deadline = time.monotonic() + 15
                    while not marker.exists() and owner.poll() is None and time.monotonic() < deadline:
                        time.sleep(0.05)
                    self.assertTrue(marker.exists(), "El descendiente no llegó a arrancar")
                    pid = int(marker.read_text(encoding="ascii"))
                    child = win32api.OpenProcess(win32con.SYNCHRONIZE, False, pid)
                    try:
                        self.assertEqual(win32event.WaitForSingleObject(child, 0), win32event.WAIT_TIMEOUT)
                        owner.kill()
                        owner.wait(timeout=10)
                        self.assertEqual(win32event.WaitForSingleObject(child, 10000), win32event.WAIT_OBJECT_0)
                    finally:
                        child.Close()
                finally:
                    if owner.poll() is None:
                        owner.kill()
