"""Pure, read-only FM1 inter-agent transport validator. No GitHub writes."""
import re
from datetime import datetime

TYPES = {'REQUEST', 'ACK', 'RESULT', 'ERROR'}
FIELDS = {'message_id', 'correlation_id', 'sender', 'recipient', 'type', 'scope', 'payload_ref', 'timestamp_utc', 'status', 'evidence_url'}
ID = re.compile(r'^[a-z0-9][a-z0-9_-]*$')

def validate(message, seen, authorized=None):
    """Return (decision, reason). authorized(sender, scope) must return True explicitly."""
    if not isinstance(message, dict) or FIELDS - message.keys():
        return 'ERROR', 'missing_required_fields'
    mid = message['message_id']
    if not isinstance(mid, str) or not ID.fullmatch(mid):
        return 'ERROR', 'invalid_message_id'
    if mid in seen:
        return ('DUPLICATE', 'already_seen') if seen[mid] == message else ('ERROR', 'message_id_conflict')
    if message['type'] not in TYPES:
        return 'ERROR', 'invalid_type'
    if not isinstance(message['correlation_id'], str) or not ID.fullmatch(message['correlation_id']):
        return 'ERROR', 'invalid_correlation'
    if message['type'] == 'REQUEST':
        if message['correlation_id'] != mid:
            return 'ERROR', 'request_correlation_mismatch'
    else:
        if message['correlation_id'] not in seen or seen[message['correlation_id']]['type'] != 'REQUEST':
            return 'ERROR', 'unknown_request'
        if message.get('in_reply_to') and message['in_reply_to'] not in seen:
            return 'ERROR', 'unknown_parent'
    try:
        ts = datetime.fromisoformat(message['timestamp_utc'].replace('Z', '+00:00'))
        if ts.utcoffset() is None or ts.utcoffset().total_seconds() != 0:
            return 'ERROR', 'timestamp_not_utc'
    except (ValueError, TypeError, AttributeError):
        return 'ERROR', 'invalid_timestamp'
    if not isinstance(message['evidence_url'], str) or not message['evidence_url'].startswith('https://github.com/'):
        return 'ERROR', 'invalid_evidence_url'
    if not all(isinstance(message[x], str) and message[x].strip() for x in ('sender', 'recipient', 'scope', 'payload_ref', 'status')):
        return 'ERROR', 'invalid_field'
    if message['type'] == 'ERROR' and not message.get('error_code'):
        return 'ERROR', 'missing_error_code'
    if authorized is None or authorized(message['sender'], message['scope']) is not True:
        return 'ERROR', 'authorization_unverified'
    return 'ACCEPT', 'transport_valid_only_no_cho_transition'
