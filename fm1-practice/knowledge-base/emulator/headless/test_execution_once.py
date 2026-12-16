"""Control tests only. Real isolation and the unmodified inventory are checked separately."""
import multiprocessing
import os
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from execution_admission import Approval
from execution_once import _approved, work_once
from execution_queue import PIN, Queue, sha
from lab_contract import plan, example


def contend(db, barrier):
    queue = Queue(db, plan, {'owner'})
    barrier.wait(timeout=20)
    if queue.claim(now=123) is not None:
        os._exit(23)  # deliberate process death after the transaction, before completion
    queue.close()


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / 'queue.db'
        self.queue = Queue(self.db, plan, {'owner', 'other'})
        self.addCleanup(self.queue.close)
        self.r = example('native-v15')
        self.e = dict(request_id='same', attempt=1, lab_commit=PIN, expires=300, request=self.r)
        self.queue.submit('owner', self.e, now=120)
        self.now = 123
        self.approval = Approval(sha(self.e), 110, 'first')
        self.intent = dict(event='AUTHORIZATION_MATCHED', at=120, consumer='owner',
                           request_id='same', attempt=1, approval_id='first',
                           envelope_sha256=sha(self.e), lab_commit=PIN)
        self.lookups = []

    def lookup(self, *key):
        self.lookups.append(key)
        return (self.approval, self.intent) if self.approval else None

    def state(self):
        return self.queue.db.execute("SELECT state FROM jobs WHERE consumer='owner' AND attempt=1").fetchone()[0]

    def invoke(self, audit, host=lambda: True):
        # Simulate the long probe to insert revocation or failure at a specific boundary.
        # No test here should even try to resolve a binary.
        with patch('execution_once._check_install'), patch('execution_once.host_probe', return_value={}), \
             patch('execution_once.LocalRuntime.input', side_effect=AssertionError('unexpected input')):
            return work_once(self.queue, self.root, self.root, self.root, lookup=self.lookup,
                             audit=audit, host_ready=host, clock=lambda: self.now)

    def test_inventory_must_pass_before_claim(self):
        with self.assertRaises(ValueError):
            work_once(self.queue, self.root, self.root, self.root, lookup=self.lookup,
                      host_ready=lambda: True, audit=self.fail)
        self.assertEqual(self.state(), 'pending')

    def test_grant_bound_to_consumer_and_admission_even_for_identical_payloads(self):
        job = self.queue.claim(now=self.now)
        def eligible(**changes):
            return _approved(self.queue, dict(job, **changes), self.r, self.lookup, lambda: self.now)
        self.assertTrue(eligible())
        for change in (dict(consumer='other'), dict(request_id='changed'), dict(attempt=2),
                       dict(expires=301), dict(lab_commit='0'*40), dict(request_sha='0'*64)):
            self.assertFalse(eligible(**change))
        for change in (dict(approval_id='other'), dict(event='PREFLIGHT_CHECKED'), dict(at=124),
                       dict(at=109), dict(extra=True), dict(at=True)):
            with patch.object(self, 'intent', dict(self.intent, **change)):
                self.assertFalse(eligible())
        self.approval = replace(self.approval, audit_id='different')
        self.assertFalse(eligible())

    def test_attempt_limit_and_ttl_even_with_matching_digests(self):
        job = self.queue.claim(now=self.now)
        for changes in (dict(attempt=4), dict(expires=3711)):
            digest = sha(dict(self.e, **changes))
            self.approval = replace(self.approval, envelope_sha256=digest)
            self.intent.update(attempt=changes.get('attempt', 1), envelope_sha256=digest)
            self.assertFalse(_approved(self.queue, dict(job, **changes), self.r,
                                       self.lookup, lambda: self.now))

    def test_host_veto_before_or_after_probe(self):
        self.assertEqual(self.invoke(self.fail, lambda: 1), 'blocked')
        self.queue.submit('other', self.e, now=123)
        self.intent['consumer'] = 'other'
        ready = iter([True, False])
        events = []
        self.assertEqual(self.invoke(events.append, lambda: next(ready)), 'blocked')
        self.assertEqual(len(events), 1)
        self.assertNotIn('token', events[0])
        self.assertEqual(len(events[0]['run_ref']), 64)

    def test_missing_grant(self):
        self.approval = None
        self.assertEqual(self.invoke(self.fail), 'blocked')
        self.assertEqual(self.lookups, [('owner', 'same', 1)])

    def test_revocation_during_preflight(self):
        self.assertEqual(self.invoke(lambda _: setattr(self, 'approval', None)), 'blocked')
        self.assertEqual(self.lookups, [('owner', 'same', 1)] * 2)

    def test_expiry_during_preflight(self):
        self.assertEqual(self.invoke(lambda _: setattr(self, 'now', 300)), 'blocked')
        self.assertEqual(len(self.lookups), 2)

    def test_failed_audit_keeps_worker_reserved(self):
        def fail(_):
            raise OSError('audit unavailable')
        with self.assertRaises(OSError):
            self.invoke(fail)
        self.assertEqual(self.state(), 'running')
        self.assertIsNone(self.invoke(self.fail))
        self.assertEqual(self.state(), 'running')

    def test_four_processes_crash_reopen_stop_confirm_retry_stale_completion(self):
        ctx = multiprocessing.get_context('spawn')
        barrier = ctx.Barrier(4)
        workers = [ctx.Process(target=contend, args=(self.db, barrier)) for _ in range(4)]
        try:
            for proc in workers:
                proc.start()
            for proc in workers:
                proc.join(25)
            self.assertEqual(sorted(p.exitcode for p in workers), [0, 0, 0, 23])
        finally:
            for proc in workers:
                if proc.is_alive():
                    proc.terminate()
                    proc.join()
        reopened = Queue(self.db, plan, {'owner'})
        self.addCleanup(reopened.close)
        old = reopened.db.execute("SELECT token FROM jobs WHERE state='running'").fetchone()[0]
        self.assertIsNone(reopened.claim(now=301))
        self.assertEqual(self.state(), 'running')
        with self.assertRaises(ValueError):
            reopened.interrupt(old)
        retry = dict(self.e, attempt=2, expires=500)
        with self.assertRaises(ValueError):
            reopened.submit('owner', retry, now=301, allow_repeat=True)
        reopened.interrupt(old, worker_confirmed_stopped=True)
        self.assertEqual(self.state(), 'interrupted')
        with self.assertRaises(ValueError):
            reopened.submit('owner', retry, now=301)
        reopened.submit('owner', retry, now=301, allow_repeat=True)
        job = reopened.claim(now=302)
        self.assertNotEqual(job['token'], old)
        self.assertFalse(_approved(reopened, job, self.r, self.lookup, lambda: 302))
        self.approval = Approval(sha(retry), 301, 'new')
        self.intent.update(at=301, approval_id='new', attempt=2, envelope_sha256=sha(retry))
        self.assertTrue(_approved(reopened, job, self.r, self.lookup, lambda: 302))
        with self.assertRaises(ValueError):
            reopened.finish(old, 'error')
        reopened.finish(job['token'], 'blocked')
        self.assertEqual(reopened.db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')


if __name__ == '__main__':
    unittest.main()
