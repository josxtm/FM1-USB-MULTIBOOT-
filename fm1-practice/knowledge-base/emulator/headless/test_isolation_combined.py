"""Independent, non-firmware tests for the combined harness."""
import os
from pathlib import Path
import subprocess
import signal
import sys
import tempfile
import unittest
from unittest.mock import patch

from isolation_combined import CAP, LIMITS, bounded_resources, cleanup, jail, network, no_listener, receive


class GuardTests(unittest.TestCase):
    def test_jail_requires_both_namespaces_and_quota(self):
        c=jail("/review/code","/review/deps","/review/assets")
        self.assertIn("--unshare-user",c)
        self.assertIn("--unshare-net",c)
        self.assertIn("--unshare-pid",c)
        self.assertIn("--die-with-parent",c)
        self.assertNotIn("--bind",c)
        i=c.index("--size")
        self.assertEqual(c[i+1:i+4],[str(CAP),"--tmpfs","/work"])

    def test_unchanged_network_denied(self):
        with patch("isolation_combined.namespace",return_value="same"):
            with self.assertRaisesRegex(RuntimeError,"unchanged"):
                network("same")

    def test_external_interface_denied(self):
        with patch("isolation_combined.namespace",return_value="different"), patch(
             "isolation_combined.socket.if_nameindex",return_value=[(1,"lo"),(2,"eth0")]):
            with self.assertRaisesRegex(RuntimeError,"non-loopback"):
                network("parent")

    def test_missing_storage_cap_denied(self):
        with patch("isolation_combined.resource.setrlimit"), patch(
             "isolation_combined.resource.getrlimit",side_effect=list(LIMITS.values())):
            with patch("isolation_combined.os.statvfs") as v:
                v.return_value.f_frsize=4096
                v.return_value.f_blocks=8192
                with self.assertRaisesRegex(RuntimeError,"volume cap"):
                    bounded_resources("/work")

    def test_unexpected_peer_connection_denied(self):
        with patch("isolation_combined.socket.create_connection") as c:
            with self.assertRaisesRegex(RuntimeError,"reachable"):
                no_listener(40005)
            c.return_value.close.assert_called_once()

    def test_truncated_receipt_denied(self):
        with subprocess.Popen([sys.executable,"-c","print('{}',end='')"],
                              stdout=subprocess.PIPE,text=True) as p:
            with self.assertRaisesRegex(RuntimeError,"receipt"):
                receive(p)

    def test_real_resource_limits_on_small_linux_probes(self):
        def probe(script):
            return subprocess.run([sys.executable,"-c",script],timeout=5,
                                  stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        cpu=probe("import resource; resource.setrlimit(resource.RLIMIT_CPU,(1,1)); exec('while True: pass')")
        self.assertEqual(cpu.returncode,-signal.SIGKILL)
        mem=probe("import resource; resource.setrlimit(resource.RLIMIT_AS,(64<<20,64<<20)); bytearray(128<<20)")
        self.assertNotEqual(mem.returncode,0)
        self.assertIn(b"MemoryError",mem.stderr)
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"cap"
            file=probe("import os, resource, sys; resource.setrlimit(resource.RLIMIT_FSIZE,(4096,4096)); "
                       + f"fd=os.open({str(target)!r},os.O_WRONLY|os.O_CREAT,0o600); "
                       + "n=os.write(fd,bytes(8192)); os.close(fd); sys.exit(0 if n==8192 else 1)")
            self.assertNotEqual(file.returncode,0)
            self.assertEqual(target.stat().st_size,4096)

    def test_real_cancellation_reaps_process_and_next_run_works(self):
        with subprocess.Popen([sys.executable,"-c","import time; time.sleep(120)"],
                              start_new_session=True) as p:
            cleanup([p])
            self.assertEqual(p.returncode,-9)
        self.assertEqual(subprocess.run([sys.executable,"-c","pass"],timeout=2).returncode,0)


if __name__ == "__main__":
    unittest.main()

