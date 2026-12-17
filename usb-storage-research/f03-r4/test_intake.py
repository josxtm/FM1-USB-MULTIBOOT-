import hashlib
from pathlib import Path
import tempfile
import unittest
from intake import review

class Intake(unittest.TestCase):
    def test_synthetic(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'dummy'
            item = dict.fromkeys('version author source license package_format host_msc_evidence'.split(), 'fixture')
            item.update(id='dummy', size_bytes=3, sha256=hashlib.sha256(b'abc').hexdigest(),
                        central_admission='BLOCKED_PROFILE')
            m = dict(schema='mwav-fm1.usb-storage.fw-intake/1', mission='USB-STORAGE-DJOS-001',
                     reference_candidate='c837351546e76b5835bcfcb8ceb0fc1a0f459b49',
                     firmwares=[item], central_contract={'host_msc_profile':None})
            for state in range(3):
                self.assertTrue(review(m,'dummy',path).startswith('BLOCKED'))
                if state == 0:
                    m['execution_authorized_by_manifest'] = True
                elif state == 1:
                    m['central_contract']['host_msc_profile'] = 'fixture'
            item['central_admission'] = 'ADMITTED'
            path.write_bytes(b'abc')
            self.assertEqual(review(m,'dummy',path),'HASH_MATCH_REVIEW_REQUIRED')
            for data in (b'abcx',b'abd'):
                path.write_bytes(data)
                with self.assertRaises(ValueError):
                    review(m,'dummy',path)
unittest.main()
