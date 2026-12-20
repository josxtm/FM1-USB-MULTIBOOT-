import base64
import errno
import json
import os
import resource
import signal
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bot_write import CBW, CSW
from fat32 import validate
from make_fixture import build
from store import BASE_PIN, B, CAP, PROFILE, Invalid, Store, canon, plan, sha
from verify_vectors import read_view

HERE = Path(__file__).resolve().parent
VECTORS = json.loads((HERE/'sectors.json').read_text())
BASE = bytes(build(0)[0])
CHANGES = {row['lba']: base64.b64decode(row['after_base64'], validate=True)
           for row in VECTORS['commands']}
C = VECTORS['expected_committed_view_sha256']
TX = '1'*64


def open_store(path, **options):
    return Store(path, BASE, profile=PROFILE, **options)


def begin(store, changes=CHANGES, tx=TX):
    result, _, pin = plan(store.image, changes)
    return store.begin(tx, len(store.records), sha(result), pin)


def command(session, lba, raw, chunk=64):
    cdb = struct.pack('>BBIBHB', 42, 0, lba, 0, len(raw)//B, 0)
    session.transfer('cbw', CBW.pack(b'USBC', 17, len(raw), 0, 0, 10, cdb.ljust(16, b'\0')))
    for offset in range(0, len(raw), chunk):
        session.transfer('out', raw[offset:offset+chunk])
    return CSW.unpack(session.transfer('csw'))


def fill(session, changes=CHANGES):
    for lba, raw in changes.items():
        if command(session, lba, raw) != (b'USBS', 17, 0, 0):
            raise RuntimeError('CSW')


def child(directory, mode):
    if mode == 'blocked':
        try:
            with open_store(directory):
                return 91
        except BlockingIOError:
            return 73
    with open_store(directory) as store:
        if mode == 'death':
            os.kill(os.getpid(), signal.SIGKILL)
        if mode == 'memory':
            try:
                bytearray(300*1024*1024)
            except MemoryError:
                return 73
            return 91
        if mode == 'sleep':
            print('locked', flush=True)
            signal.pause()
        if mode == 'receipt':
            print(json.dumps(store.receipt(TX), sort_keys=True))
            return 0
        session = begin(store)
        fill(session)
        if mode == 'fsize':
            signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
            resource.setrlimit(resource.RLIMIT_FSIZE, (4096,4096))
            try:
                session.publish()
            except OSError as error:
                if error.errno == errno.EFBIG and store.fd is None:
                    print('kernel EFBIG at RLIMIT_FSIZE=4096')
                    return 73
                raise
            return 91
        if mode == 'before':
            with patch('store.os.replace', side_effect=lambda *a, **k: os.kill(os.getpid(), signal.SIGKILL)):
                session.publish()
        if mode == 'after':
            replace = os.replace
            def replaced(*args, **kwargs):
                replace(*args, **kwargs)
                os.kill(os.getpid(), signal.SIGKILL)
            with patch('store.os.replace', side_effect=replaced):
                session.publish()
        if mode == 'lost':
            session.publish()
            os.kill(os.getpid(), signal.SIGKILL)
    return 91


class Hardening(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        with open_store(self.directory, create=True):
            pass

    def child(self, mode, rc=73):
        result = subprocess.run([sys.executable, __file__, 'child', str(self.directory), mode],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, rc, result.stdout+result.stderr)
        return result.stdout.strip()

    def test_exact_vectors_receipt_and_source_integrity(self):
        self.assertEqual(sha(BASE), BASE_PIN)
        for vector in VECTORS['commands']:
            lba = vector['lba']
            self.assertEqual(sha(BASE[lba*B:(lba+1)*B]), vector['before_sha256'])
            self.assertEqual(sha(CHANGES[lba]), vector['after_sha256'])
        with open_store(self.directory) as store:
            session = begin(store)
            for i,(lba,raw) in enumerate(CHANGES.items(),1):
                self.assertEqual(command(session,lba,raw), (b'USBS',17,0,0))
                if i in (1,13,14):
                    self.assertEqual(store.view_sha, BASE_PIN)
                    self.assertIsNone(store.receipt(TX))
            receipt = session.publish()
            self.assertEqual(receipt['view'], C)
            read_view(store.image, VECTORS)
        self.assertEqual(json.loads(self.child('receipt',0)), receipt)
        self.assertEqual(sha(BASE), BASE_PIN)

    def test_reverse_order_and_replay(self):
        with open_store(self.directory) as store:
            session = begin(store)
            fill(session, dict(reversed(list(CHANGES.items()))))
            self.assertEqual(session.publish()['view'], C)
            with self.assertRaises(Invalid):
                begin(store)
            with self.assertRaises(Invalid):
                session.publish()

    def test_fat_validator_mandatory_even_with_matching_pins(self):
        cases = []
        for vector in VECTORS['negative_overlays']:
            changes = CHANGES.copy()
            del changes[vector['omit_lba']]
            cases.append(changes)
        for targets, offset, value in [((1,7),488,1), ((1072,),92,512)]:
            changes = CHANGES.copy()
            for lba in targets:
                sector = bytearray(changes[lba])
                struct.pack_into('<I', sector, offset, value)
                changes[lba] = bytes(sector)
            cases.append(changes)
        for changes in cases:
            with self.subTest(lbas=list(changes)), open_store(self.directory) as store:
                session = begin(store, changes)
                fill(session, changes)
                with self.assertRaisesRegex(ValueError, 'FAT32:'):
                    session.publish()
                self.assertEqual(store.view_sha, BASE_PIN)
                self.assertIsNone(store.receipt(TX))

    def test_validator_rejects_mutable_and_corrupt_pcm(self):
        self.assertEqual(validate(BASE).view_sha256, BASE_PIN)
        with self.assertRaises(ValueError):
            validate(bytearray(BASE))
        lba = 1072 + 19 - 2
        sector = bytearray(BASE[lba*B:(lba+1)*B])
        sector[:4] = b'OOPS'
        with self.assertRaisesRegex(ValueError, 'PCM WAV'):
            validate(plan(BASE,{lba:bytes(sector)})[0])

    def test_wrong_profiles_and_base(self):
        for profile in (None, '', 'F03', 'synthetic-rw-pinned-v1'):
            with self.assertRaises(Invalid):
                Store(self.directory, BASE, profile=profile)
        with self.assertRaisesRegex(Invalid, 'base pin'):
            Store(self.directory, bytes(build(1)[0]), profile=PROFILE)

    def test_two_processes_and_death(self):
        with open_store(self.directory):
            self.child('blocked')
        self.child('death', -signal.SIGKILL)
        with open_store(self.directory) as store:
            self.assertEqual(store.view_sha, BASE_PIN)

    def test_interruption_before_replace(self):
        self.child('before', -signal.SIGKILL)
        with open_store(self.directory) as store:
            self.assertIsNone(store.receipt(TX))
            self.assertEqual(store.view_sha, BASE_PIN)
            self.assertFalse((self.directory/'pending').exists())

    def test_interruption_after_replace(self):
        self.child('after', -signal.SIGKILL)
        with open_store(self.directory) as store:
            self.assertEqual(store.receipt(TX)['view'], C)
            read_view(store.image, VECTORS)

    def test_response_lost_after_sync(self):
        self.child('lost', -signal.SIGKILL)
        with open_store(self.directory) as store:
            self.assertEqual(store.receipt(TX)['view'], C)
            with self.assertRaises(Invalid):
                begin(store)

    def test_corruption_and_missing_state(self):
        state = self.directory/'state'
        raw = state.read_bytes()
        for bad in (raw[:-1], bytes([raw[0]^1])+raw[1:]):
            state.write_bytes(bad)
            with self.assertRaisesRegex(Invalid,'checksum'):
                open_store(self.directory)
        state.unlink()
        with self.assertRaises(FileNotFoundError):
            open_store(self.directory)

    def test_disconnect_cancels_and_releases(self):
        store = open_store(self.directory)
        self.addCleanup(store.close)
        session = begin(store)
        fill(session)
        store.disconnect()
        with self.assertRaisesRegex(Invalid, 'closed'):
            session.publish()
        with open_store(self.directory) as reopened:
            self.assertEqual(reopened.view_sha, BASE_PIN)
            self.assertIsNone(reopened.receipt(TX))

    def test_corrupted_committed_prefix_with_recomputed_file_digest(self):
        self.child('lost', -signal.SIGKILL)
        state = self.directory/'state'
        body, _, _ = state.read_bytes().rpartition(b'\n')
        value = json.loads(body)
        value['records'][0]['prefix'] = '0'*64
        body = canon(value)
        state.write_bytes(body+b'\n'+sha(body).encode('ascii'))
        with self.assertRaisesRegex(Invalid, 'journal history'):
            open_store(self.directory)

    def test_obsolete_generation_and_full_rollback_with_external_checkpoint(self):
        state = self.directory/'state'
        previous = state.read_bytes()
        with open_store(self.directory) as store:
            session = begin(store)
            fill(session)
            receipt = session.publish()
            with self.assertRaisesRegex(Invalid,'stale generation'):
                store.begin('2'*64,0,C,receipt['plan'])
        checkpoint = (receipt['generation'],receipt['prefix'])
        with open_store(self.directory,expected_checkpoint=checkpoint) as store:
            self.assertEqual(store.receipt(TX),receipt)
        state.write_bytes(previous)
        with self.assertRaisesRegex(Invalid,'checkpoint'):
            open_store(self.directory, expected_checkpoint=checkpoint)

    def test_reset_and_stale_session_at_three_boundaries(self):
        for boundary in ('out','ready','all'):
            with self.subTest(boundary=boundary), open_store(self.directory) as store:
                session = begin(store)
                lba,raw = next(iter(CHANGES.items()))
                if boundary == 'all':
                    fill(session)
                else:
                    cdb = struct.pack('>BBIBHB',42,0,lba,0,1,0)
                    session.transfer('cbw',CBW.pack(b'USBC',17,B,0,0,10,cdb.ljust(16,b'\0')))
                    for offset in range(0, B if boundary=='ready' else 64, 64):
                        session.transfer('out',raw[offset:offset+64])
                store.reset()
                replacement = begin(store)
                with self.assertRaisesRegex(Invalid,'stale'):
                    session.publish()
                self.assertIs(store.active,replacement)
                self.assertEqual(store.view_sha,BASE_PIN)

    def test_wrong_approval(self):
        with open_store(self.directory) as store:
            session = store.begin(TX,0,C,'0'*64)
            fill(session)
            with self.assertRaisesRegex(Invalid,'approval'):
                session.publish()

    def test_sector_budget_and_repeated_lba(self):
        with open_store(self.directory) as store:
            session = begin(store)
            command(session,1200,b'X'*(16*B))
            command(session,1216,b'Y'*(16*B))
            self.assertEqual(len(session.pending),32)
            command(session,1200,b'Z'*B)
            self.assertEqual(len(session.pending),32)
            with self.assertRaisesRegex(Invalid,'sector budget'):
                command(session,1232,b'X'*B)

    def test_repeated_operations_and_wire_bytes(self):
        with open_store(self.directory) as store:
            session = begin(store)
            with self.assertRaisesRegex(Invalid,'operation or byte'):
                for _ in range(52):
                    command(session,1200,b'X'*B,chunk=1)
            self.assertEqual(session.ops,513)
            self.assertIsNone(store.active)
            session = begin(store)
            with self.assertRaisesRegex(Invalid,'operation or byte'):
                for _ in range(4):
                    command(session,1200,b'X'*(16*B))
            self.assertGreater(session.nbytes,24576)
            self.assertLessEqual(session.ops,512)

    def test_time_budget_and_incomplete(self):
        with open_store(self.directory) as store:
            session = begin(store)
            session.deadline = 0
            with self.assertRaisesRegex(Invalid,'time budget'):
                session.publish()
            session = begin(store)
            session.transfer('cbw',CBW.pack(b'USBC',17,B,0,0,10,
                struct.pack('>BBIBHB',42,0,1200,0,1,0).ljust(16,b'\0')))
            with self.assertRaisesRegex(Invalid,'incomplete'):
                session.publish()

    def test_kernel_file_quota(self):
        self.assertEqual(self.child('fsize'),'kernel EFBIG at RLIMIT_FSIZE=4096')
        self.assertEqual((self.directory/'pending').stat().st_size,4096)
        with open_store(self.directory) as store:
            self.assertFalse((self.directory/'pending').exists())
            self.assertIsNone(store.receipt(TX))
            self.assertEqual(store.view_sha,BASE_PIN)

    def test_state_capacity_and_recovery(self):
        with open_store(self.directory) as store:
            with self.assertRaisesRegex(Invalid,'journal capacity'):
                store._save(['x'*CAP])
            self.assertFalse((self.directory/'pending').exists())
        with open_store(self.directory) as store:
            self.assertEqual(store.view_sha,BASE_PIN)

    def test_worker_hard_memory_and_wall_timeout(self):
        self.child('memory')
        process = subprocess.Popen([sys.executable,__file__,'child',str(self.directory),'sleep'],
                                   stdout=subprocess.PIPE,text=True)
        try:
            # Read readiness with a bound so the failing test cannot hang.
            import select
            self.assertTrue(select.select([process.stdout],[],[],5)[0])
            self.assertEqual(process.stdout.readline().strip(),'locked')
            with self.assertRaises(subprocess.TimeoutExpired):
                process.wait(timeout=0.1)
            process.kill()
            self.assertEqual(process.wait(timeout=5),-signal.SIGKILL)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            process.stdout.close()
        with open_store(self.directory) as store:
            self.assertEqual(store.view_sha,BASE_PIN)


if __name__ == '__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child':
        sys.exit(child(Path(sys.argv[2]),sys.argv[3]))
    unittest.main()
