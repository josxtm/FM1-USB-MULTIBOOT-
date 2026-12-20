"""R11 producer-side supplemental QA: preserve a committed generation on ENOSPC."""
import errno
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from guarded import B, PROFILE, Store, plan, sha
from test_integrated import send


class PublishedGeneration(unittest.TestCase):
    def test_enospc_then_reopen_and_retry(self):
        base = bytes(8 * B)
        pin = sha(base)
        tx1, tx2 = "a" * 64, "b" * 64
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "state"
            with Store(tmp, base, profile=PROFILE, create=True) as store:
                c1 = {1: b"P" * B}
                view1, _, plan1 = plan(base, c1)
                first = store.begin(tx1, sha(view1), plan1)
                send(first, c1)
                receipt1 = first.publish()
                self.assertEqual(receipt1["generation"], 1)
                published = journal.read_bytes()
                c2 = {1: b"Q" * B}
                view2, _, plan2 = plan(view1, c2)
                second = store.begin(tx2, sha(view2), plan2)
                send(second, c2)
                self.assertIsNone(store.receipt(tx2))
                real_open = Path.open

                def full_pending(path, *args, **kwargs):
                    if path == journal.with_name("pending"):
                        return open("/dev/full", "wb")
                    return real_open(path, *args, **kwargs)

                with patch.object(Path, "open", full_pending):
                    with self.assertRaises(OSError) as exc:
                        second.publish()
                self.assertEqual(exc.exception.errno, errno.ENOSPC)
                self.assertEqual(journal.read_bytes(), published)
            with Store(tmp, base, profile=PROFILE) as store:
                self.assertEqual(store.image, view1)
                self.assertEqual(store.receipt(tx1), receipt1)
                self.assertIsNone(store.receipt(tx2))
                retry = store.begin(tx2, sha(view2), plan2)
                send(retry, c2)
                receipt2 = retry.publish()
                self.assertEqual(receipt2["generation"], 2)
            with Store(tmp, base, profile=PROFILE) as store:
                self.assertEqual(store.receipt(tx1), receipt1)
                self.assertEqual(store.receipt(tx2), receipt2)
                self.assertEqual(store.image, view2)
                self.assertEqual(sha(store.base), pin)


if __name__ == "__main__":
    unittest.main(verbosity=2)

