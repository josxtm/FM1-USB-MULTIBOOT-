"""E03: private Linux admission boundary for E01. No listener or credentials."""
import hashlib
import hmac
import json
import socket
import struct
import time
from dataclasses import dataclass
from types import MappingProxyType

from execution_queue import HEX, ID, PIN, TERMINAL, canonical

MAX_MESSAGE = 65536
MAX_APPROVAL_AGE = 3600
FIELDS = {'request_id', 'attempt', 'lab_commit', 'expires', 'request'}


class Denied(ValueError):
    """Fixed outward error; never forwards parser/DB errors or raw input."""


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate key')
        result[key] = value
    return result


def _invalid_number(_):
    raise ValueError('unsupported number')


def parse(raw, *, expected_pin=PIN):
    if type(raw) is not bytes or not 1 <= len(raw) <= MAX_MESSAGE:
        raise Denied('admission denied')
    try:
        envelope = json.loads(raw.decode('utf-8'), object_pairs_hook=_pairs,
                              parse_constant=_invalid_number, parse_float=_invalid_number)
        if (type(envelope) is not dict or set(envelope) != FIELDS
                or type(envelope['request_id']) is not str
                or not ID.fullmatch(envelope['request_id'])
                or type(envelope['attempt']) is not int or not 1 <= envelope['attempt'] <= 100
                or type(envelope['expires']) is not int or envelope['expires'] >= 2**63
                or envelope['lab_commit'] != expected_pin or type(envelope['request']) is not dict):
            raise ValueError('schema')
        return envelope, hashlib.sha256(canonical(envelope)).hexdigest()
    except (ValueError, RecursionError):
        raise Denied('admission denied') from None


@dataclass(frozen=True)
class Approval:
    envelope_sha256: str
    valid_from: int
    audit_id: str  # opaque private approval-record ID, not an external URL


class Admission:
    """Trusted composition: pinned Queue(plan), private UID map and approval snapshot.

    Peer is the same connected AF_UNIX stream used for one request and its reply.
    The local transport must enforce size/deadline before buffering, and must not
    relay arbitrary clients under its own UID. No transport is installed here.
    """
    def __init__(self, queue, uid_map, approvals, *, record_admission, clock=time.time):
        mapping = dict(uid_map)
        if (not mapping or any(type(uid) is not int or not 0 < uid < 2**32-1
                or type(name) is not str or not ID.fullmatch(name)
                or name not in queue.allowed for uid, name in mapping.items())
                or len(set(mapping.values())) != len(mapping)):
            raise ValueError('invalid UID mapping')
        records = dict(approvals)
        for key, item in records.items():
            if (type(key) is not tuple or len(key) != 3 or key[0] not in mapping.values()
                    or type(key[1]) is not str or not ID.fullmatch(key[1])
                    or type(key[2]) is not int or not 1 <= key[2] <= 100
                    or type(item) is not Approval
                    or type(item.envelope_sha256) is not str
                    or not HEX.fullmatch(item.envelope_sha256)
                    or type(item.valid_from) is not int or not 0 <= item.valid_from < 2**63
                    or type(item.audit_id) is not str or not ID.fullmatch(item.audit_id)):
                raise ValueError('invalid approval record')
        self._queue = queue
        self._uids = MappingProxyType(mapping)
        self._approvals = MappingProxyType(records)
        if not callable(record_admission):
            raise ValueError('missing private audit sink')
        self._record_admission = record_admission
        self._clock = clock

    def _principal(self, peer):
        try:
            if (type(peer) is not socket.socket or peer.family != socket.AF_UNIX
                    or peer.getsockopt(socket.SOL_SOCKET, socket.SO_TYPE) != socket.SOCK_STREAM):
                raise ValueError('transport')
            peer.getpeername()  # a listener or closed socket is not a request peer
            creds = struct.Struct('=iII')
            pid, uid, _ = creds.unpack(peer.getsockopt(
                socket.SOL_SOCKET, socket.SO_PEERCRED, creds.size))
            if pid <= 0:
                raise ValueError('peer')
            return self._uids[uid]
        except (AttributeError, OSError, ValueError, KeyError, struct.error):
            raise Denied('admission denied') from None

    def submit(self, peer, raw):
        principal = self._principal(peer)
        envelope, digest = parse(raw, expected_pin=self._queue.lab_pin)
        key = (principal, envelope['request_id'], envelope['attempt'])
        approval = self._approvals.get(key)
        now = int(self._clock())
        if (approval is None or not hmac.compare_digest(approval.envelope_sha256, digest)
                or not approval.valid_from <= now < envelope['expires']
                or envelope['expires'] - approval.valid_from > MAX_APPROVAL_AGE):
            raise Denied('admission denied')
        # Intent, not completion. Sink must commit before returning, or raise.
        # DB outcomes are reconciled by E02/E05; do not claim atomic dual writes.
        self._record_admission({'event': 'AUTHORIZATION_MATCHED', 'at': now,
                                'consumer': principal, 'request_id': key[1],
                                'attempt': key[2], 'approval_id': approval.audit_id,
                                'envelope_sha256': digest, 'lab_commit': self._queue.lab_pin})
        try:
            state = self._queue.submit(principal, envelope, now=now,
                                       allow_repeat=(envelope['attempt'] > 1))
        except (ValueError, TypeError, RecursionError):
            raise Denied('admission denied') from None
        # These fields are safe for the authenticated requester; no job contents.
        return {'request_id': key[1], 'attempt': key[2], 'state': state}

    def status(self, peer, request_id, attempt):
        """Return a projection to the owner only; never return a run token or path.

        verified means E01's state as written by the trusted E02 worker, NOT a
        second verification here. Worker must perform independent re-read.
        """
        principal = self._principal(peer)
        if (type(request_id) is not str or not ID.fullmatch(request_id)
                or type(attempt) is not int or not 1 <= attempt <= 100):
            raise Denied('admission denied')
        row = self._queue.db.execute(
            'SELECT state,receipt_sha FROM jobs WHERE consumer=? AND request_id=? AND attempt=?',
            (principal, request_id, attempt)).fetchone()
        if row is None:
            return None
        state, digest = row
        if (state not in TERMINAL | {'pending', 'running'}
                or (state == 'verified' and (type(digest) is not str or not HEX.fullmatch(digest)))
                or (state != 'verified' and digest is not None)):
            raise Denied('inconsistent queue state')
        return {'request_id': request_id, 'attempt': attempt, 'state': state,
                'receipt_sha256': digest}
