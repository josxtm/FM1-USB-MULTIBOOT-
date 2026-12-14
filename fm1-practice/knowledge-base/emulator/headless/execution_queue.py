"""Private queue core, not a network service or a firmware executor.
Only a trusted admission adapter and a trusted worker may call this API.
"""
import hashlib
import json
import re
import secrets
import sqlite3
from contextlib import contextmanager

PIN = 'ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee'
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,79}')
HEX = re.compile(r'[0-9a-f]{64}')
TERMINAL = {'verified', 'blocked', 'error', 'interrupted', 'expired'}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False).encode()


def sha(value):
    return hashlib.sha256(canonical(value)).hexdigest()


class Queue:
    def __init__(self, path, planner, allowed_consumers, *, lab_pin=PIN):
        if type(lab_pin) is not str or not re.fullmatch(r'[0-9a-f]{40}', lab_pin) or lab_pin == '0'*40:
            raise ValueError('invalid release pin')
        self._lab_pin = lab_pin
        # Caller provisions the DB and its parent on private durable storage.
        self.db = sqlite3.connect(path, isolation_level=None, timeout=5)
        self.db.row_factory = sqlite3.Row
        self.planner = planner
        self.allowed = frozenset(allowed_consumers)
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.execute('''CREATE TABLE IF NOT EXISTS jobs (
          consumer TEXT, request_id TEXT, attempt INTEGER, request_sha TEXT NOT NULL,
          request_json BLOB NOT NULL, lab_commit TEXT NOT NULL, expires INTEGER NOT NULL,
          state TEXT NOT NULL, token TEXT, receipt_sha TEXT,
          PRIMARY KEY (consumer, request_id, attempt))''')
        self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS single_running ON jobs(state) WHERE state='running'")
        # A queue belongs to one immutable runtime release. Never reuse jobs or
        # approvals from a different release, including a candidate variant.
        try:
            with self.transaction():
                self.db.execute('CREATE TABLE IF NOT EXISTS queue_identity (singleton INTEGER PRIMARY KEY CHECK(singleton=1), lab_commit TEXT NOT NULL)')
                row = self.db.execute('SELECT lab_commit FROM queue_identity WHERE singleton=1').fetchone()
                if ((row is not None and row[0] != self.lab_pin)
                        or self.db.execute('SELECT 1 FROM jobs WHERE lab_commit != ? LIMIT 1', (self.lab_pin,)).fetchone()):
                    raise ValueError('queue release mismatch')
                if row is None:
                    self.db.execute('INSERT INTO queue_identity VALUES (1,?)', (self.lab_pin,))
        except BaseException:
            self.db.close()
            raise

    @property
    def lab_pin(self):
        return self._lab_pin

    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def submit(self, principal, envelope, *, now, allow_repeat=False):
        # principal is bound by the trusted adapter, never read from a public payload.
        if set(envelope) != {'request_id','attempt','lab_commit','expires','request'}:
            raise ValueError('invalid envelope')
        key, attempt, expires = (envelope[k] for k in ('request_id','attempt','expires'))
        if (principal not in self.allowed or not isinstance(key, str) or not ID.fullmatch(key)
                or type(attempt) is not int or not 1 <= attempt <= 100
                or type(expires) is not int or type(now) is not int or expires <= now
                or envelope['lab_commit'] != self.lab_pin):
            raise ValueError('admission denied')
        if (self.lab_pin == PIN and isinstance(envelope['request'], dict)
                and isinstance(envelope['request'].get('profile'), str)
                and envelope['request']['profile'].startswith('candidate-')):
            raise ValueError('candidate requires separate release')
        raw = canonical(envelope['request'])
        if len(raw) > 65536:
            raise ValueError('request quota')
        digest = hashlib.sha256(raw).hexdigest()
        planned = self.planner(envelope['request'])
        if planned['status'] != 'PLANNED_NOT_EXECUTED' or planned['request_sha256'] != digest:
            raise ValueError('contract mismatch')
        with self.transaction():
            rows = self.db.execute('SELECT * FROM jobs WHERE consumer=? AND request_id=? ORDER BY attempt', (principal,key)).fetchall()
            if any(row['request_sha'] != digest or row['lab_commit'] != self.lab_pin for row in rows):
                raise ValueError('immutable request identity conflict')
            existing = next((row for row in rows if row['attempt'] == attempt), None)
            if existing:
                if existing['expires'] != expires:
                    raise ValueError('immutable expiry conflict')
                return existing['state']
            if not rows:
                if attempt != 1:
                    raise ValueError('first attempt must be 1')
            elif (allow_repeat is not True or attempt != rows[-1]['attempt']+1
                  or rows[-1]['state'] not in TERMINAL):
                raise ValueError('repeat requires explicit authorization and terminal prior attempt')
            self.db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,?,?,\'pending\',NULL,NULL)',
                            (principal,key,attempt,digest,raw,self.lab_pin,expires))
        return 'pending'

    def claim(self, *, now):
        with self.transaction():
            self.db.execute("UPDATE jobs SET state='expired' WHERE state='pending' AND expires<=?", (now,))
            if self.db.execute("SELECT 1 FROM jobs WHERE state='running'").fetchone():
                return None
            row = self.db.execute("SELECT * FROM jobs WHERE state='pending' ORDER BY rowid LIMIT 1").fetchone()
            if row is None:
                return None
            token = secrets.token_hex(32)
            self.db.execute("UPDATE jobs SET state='running',token=? WHERE consumer=? AND request_id=? AND attempt=?",
                            (token,row['consumer'],row['request_id'],row['attempt']))
            return dict(row, state='running', token=token)

    def finish(self, token, state, *, receipt_sha=None):
        # 'verified' is only for a trusted worker after real dispatcher + re-read.
        if state not in {'verified','blocked','error'} or (state=='verified' and
                (not isinstance(receipt_sha,str) or not HEX.fullmatch(receipt_sha))) or (state!='verified' and receipt_sha is not None):
            raise ValueError('invalid terminal evidence')
        with self.transaction():
            n = self.db.execute("UPDATE jobs SET state=?,receipt_sha=?,token=NULL WHERE state='running' AND token=?",
                                (state,receipt_sha,token)).rowcount
            if n != 1:
                raise ValueError('stale or invalid claim')

    def interrupt(self, token, *, worker_confirmed_stopped=False):
        # Never reclaim on a clock alone: a previous process might still execute.
        if worker_confirmed_stopped is not True:
            raise ValueError('recovery requires trusted confirmation')
        with self.transaction():
            n = self.db.execute("UPDATE jobs SET state='interrupted',token=NULL WHERE state='running' AND token=?", (token,)).rowcount
            if n != 1:
                raise ValueError('stale or invalid claim')

    def close(self):
        self.db.close()
