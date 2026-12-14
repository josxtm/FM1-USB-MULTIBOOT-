"""E03 tests use E01 SQLite and pinned contract v1; they do not launch engines."""
import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from execution_admission import Admission, Approval, Denied, parse
from execution_queue import PIN, Queue

from lab_contract import WASM_MODES, PROFILES, example, plan


def msg(request=None, **fields):
    return json.dumps(dict(dict(request_id='pilot', attempt=1, lab_commit=PIN,
                                expires=100, request=example('sloop-wasm') if request is None
                                else request), **fields)).encode()


def approval(raw, *, valid_from=1, audit_id='approval-1'):
    return Approval(parse(raw)[1], valid_from, audit_id)


class TestAdmission(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / 'queue.sqlite'
        self.queue = self.open()
        self.addCleanup(self.queue.close)
        self.peer, self.client = socket.socketpair()
        self.addCleanup(self.peer.close)
        self.addCleanup(self.client.close)
        self.now = 10
        self.journal = []
        self.raw = msg()
        self.records = {('screen', 'pilot', 1): approval(self.raw)}
        self.gate = self.admission()

    def open(self):
        return Queue(self.db, plan, {'screen', 'fwi-001'})

    def admission(self, *, queue=None, name='screen', records=None, uid=None, sink=None):
        return Admission(self.queue if queue is None else queue,
                         {os.geteuid() if uid is None else uid: name},
                         self.records if records is None else records,
                         record_admission=self.journal.append if sink is None else sink,
                         clock=lambda: self.now)

    def test_kernel_peer_and_no_identity_in_payload(self):
        denied = self.admission(uid=os.geteuid() + 1)
        with self.assertRaises(Denied):
            denied.submit(self.peer, self.raw)
        with self.assertRaises(Denied):
            self.gate.submit(self.peer, msg(consumer='screen'))
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp:
            with self.assertRaises(Denied):
                self.gate.submit(tcp, self.raw)
        closed = self.peer.dup()
        closed.close()
        with self.assertRaises(Denied):
            self.gate.submit(closed, self.raw)
        self.assertEqual(self.gate.submit(self.peer, self.raw)['state'], 'pending')

    def test_unknown_approval_and_cross_consumer_output(self):
        other = self.admission(name='fwi-001', records={})
        with self.assertRaises(Denied):
            other.submit(self.peer, self.raw)
        self.gate.submit(self.peer, self.raw)
        job = self.queue.claim(now=10)
        self.queue.finish(job['token'], 'verified', receipt_sha='4' * 64)  # mock only
        self.assertIsNone(other.status(self.peer, 'pilot', 1))
        self.assertIsNone(other.status(self.peer, 'absent', 1))
        self.assertEqual(self.gate.status(self.peer, 'pilot', 1),
                         {'request_id': 'pilot', 'attempt': 1, 'state': 'verified',
                          'receipt_sha256': '4' * 64})

    def test_audit_record_and_projection_allowlists(self):
        self.gate.submit(self.peer, self.raw)
        self.queue.claim(now=10)
        self.assertEqual(self.gate.status(self.peer, 'pilot', 1),
                         {'request_id': 'pilot', 'attempt': 1, 'state': 'running',
                          'receipt_sha256': None})
        self.assertEqual(self.journal, [
            {'event': 'AUTHORIZATION_MATCHED', 'at': 10, 'consumer': 'screen',
             'request_id': 'pilot', 'attempt': 1, 'approval_id': 'approval-1',
             'envelope_sha256': parse(self.raw)[1], 'lab_commit': PIN}
        ])

    def test_sink_error_fails_before_queue(self):
        def outage(_):
            raise OSError('synthetic disk unavailable')
        gate = self.admission(sink=outage)
        with self.assertRaises(OSError):
            gate.submit(self.peer, self.raw)
        self.assertIsNone(self.gate.status(self.peer, 'pilot', 1))

    def test_mutation_and_parser_fail_closed(self):
        inputs = [b'\xff', b'x' * 65537, b'["no"]', b'[' * 1100 + b']' * 1100,
                  self.raw.replace(b'"attempt": 1', b'"attempt": 1, "attempt": 1'),
                  self.raw.replace(b'2800', b'NaN'),
                  self.raw.replace(b'2800', b'1e999'),
                  msg(attempt=True), msg(expires=2**63), msg(expires=99), msg(attempt=2),
                  msg(lab_commit='0' * 40), msg(request_id='another'),
                  msg(dict(example('sloop-wasm'), duration_ms=1200))]
        for i, raw in enumerate(inputs):
            with self.subTest(case=i), self.assertRaisesRegex(Denied, '^admission denied$'):
                self.gate.submit(self.peer, raw)
        self.assertEqual(self.journal, [])
        self.assertIsNone(self.gate.status(self.peer, 'pilot', 1))

    def test_approval_is_private_snapshot(self):
        records = dict(self.records)
        gate = self.admission(records=records)
        records.clear()
        self.assertEqual(gate.submit(self.peer, self.raw)['state'], 'pending')
        with self.assertRaises(Denied):
            self.admission(records={}).submit(self.peer, self.raw)

    def test_exact_expiry_future_approval_and_ttl(self):
        self.gate.submit(self.peer, self.raw)
        self.now = 100
        with self.assertRaises(Denied):
            self.gate.submit(self.peer, self.raw)
        self.assertIsNone(self.queue.claim(now=100))
        self.assertEqual(self.gate.status(self.peer, 'pilot', 1)['state'], 'expired')
        for raw, start in ((msg(expires=150), 101), (msg(expires=3602), 1)):
            with self.subTest(start=start):
                gate = self.admission(records={('screen','pilot',1): approval(raw, valid_from=start)})
                with self.assertRaises(Denied):
                    gate.submit(self.peer, raw)

    def test_duplicate_race_and_no_second_claim(self):
        def submit(_):
            q = self.open()
            try:
                return self.admission(queue=q).submit(self.peer, self.raw)['state']
            finally:
                q.close()
        with ThreadPoolExecutor(4) as executor:
            self.assertEqual(list(executor.map(submit, range(16))), ['pending'] * 16)
        self.assertEqual(self.queue.db.execute('SELECT count(*) FROM jobs').fetchone()[0], 1)
        self.assertIsNotNone(self.queue.claim(now=11))
        self.assertEqual(self.gate.submit(self.peer, self.raw)['state'], 'running')
        self.assertIsNone(self.queue.claim(now=11))

    def test_explicit_repeat_and_immutability(self):
        self.gate.submit(self.peer, self.raw)
        job = self.queue.claim(now=10)
        second = msg(attempt=2, expires=101)
        altered = msg(dict(example('sloop-wasm'), duration_ms=1500), attempt=2, expires=101)
        self.assertEqual(self.gate.submit(self.peer, self.raw)['state'], 'running')
        with self.assertRaises(Denied):
            self.gate.submit(self.peer, second)
        def gate_for(raw):
            return self.admission(records={**self.records, ('screen', 'pilot', 2): approval(raw)})
        with self.assertRaises(Denied):
            gate_for(second).submit(self.peer, second)  # first attempt still running
        self.queue.finish(job['token'], 'error')
        with self.assertRaises(Denied):
            gate_for(altered).submit(self.peer, altered)
        self.assertEqual(gate_for(second).submit(self.peer, second)['state'], 'pending')
        self.assertEqual(self.queue.claim(now=11)['attempt'], 2)

    def test_four_wasm_profiles_only_plan_no_engine(self):
        names = [name for name, spec in PROFILES.items() if spec['mode'] in WASM_MODES]
        self.assertEqual(len(names), 4)
        for name in names:
            with self.subTest(profile=name):
                req = example(name)
                raw = msg(req, request_id=name)
                gate = self.admission(records={('screen', name, 1): approval(raw)})
                self.assertEqual(gate.submit(self.peer, raw)['state'], 'pending')
                for mutated in (dict(req, mode='FULL_SYSTEM'),
                                dict(req, engine_sha256='0'*64),
                                dict(req, subject_sha256='0'*64),
                                dict(req, kit='unapproved'),
                                dict(req, events=[{'at_ms': 1, 'type': 'sysex'}])):
                    bad = msg(mutated, request_id='negative')
                    vetted = self.admission(records={('screen','negative',1): approval(bad)})
                    with self.assertRaises(Denied):
                        vetted.submit(self.peer, bad)  # trusted approval cannot bypass v1
        self.assertEqual(self.queue.db.execute('SELECT count(*) FROM jobs').fetchone()[0], 4)

    def test_process_exit_after_claim_is_not_replayed(self):
        self.gate.submit(self.peer, self.raw)
        source = """import os, sys
from execution_queue import Queue
from lab_contract import plan
q=Queue(sys.argv[1],plan,{'screen'})
job=q.claim(now=11)
if not job: sys.exit(5)
os._exit(23)
"""
        result = subprocess.run([sys.executable, '-c', source, str(self.db)], timeout=15)
        self.assertEqual(result.returncode, 23)
        q = self.open()
        try:
            self.assertIsNone(q.claim(now=100))
            self.assertEqual(self.admission(queue=q).status(self.peer, 'pilot', 1)['state'], 'running')
            token = q.db.execute("SELECT token FROM jobs WHERE state='running'").fetchone()[0]
            with self.assertRaises(ValueError):
                q.interrupt(token)
            # subprocess.run has reaped this worker; no emulator child was spawned.
            q.interrupt(token, worker_confirmed_stopped=True)
            with self.assertRaises(ValueError):
                q.finish(token, 'error')
            self.assertIsNone(q.claim(now=101))
            self.assertEqual(self.admission(queue=q).status(self.peer, 'pilot', 1)['state'], 'interrupted')
        finally:
            q.close()


if __name__ == '__main__':
    unittest.main()
