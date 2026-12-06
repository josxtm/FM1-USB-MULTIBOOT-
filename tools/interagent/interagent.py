"""Pure, read-only FM1 inter-agent transport validator. No GitHub writes."""
import re
from datetime import datetime

TYPES = {'REQUEST', 'ACK', 'RESULT', 'ERROR'}
FIELDS = {'message_id', 'correlation_id', 'sender', 'recipient', 'type', 'scope', 'payload_ref', 'timestamp_utc', 'status', 'evidence_url'}
ID = re.compile(r'^[a-z0-9][a-z0-9_-]*$')

def validate(message, seen, authorized=None, verified_actor=None):
    """Validate transport only. verified_actor must come from trusted GitHub API metadata, never message payload."""
    if not isinstance(message, dict) or FIELDS - message.keys():
        return 'ERROR', 'missing_required_fields'
    mid = message['message_id']
    if not isinstance(mid, str) or not ID.fullmatch(mid):
        return 'ERROR', 'invalid_message_id'
    if not isinstance(message['type'], str) or message['type'] not in TYPES:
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
    from urllib.parse import urlsplit
    try:
        url = urlsplit(message['evidence_url'])
        valid_url = url.scheme == 'https' and url.hostname == 'github.com' and not url.username and not url.password and url.port in (None, 443)
    except (ValueError, TypeError, AttributeError):
        valid_url = False
    if not valid_url:
        return 'ERROR', 'invalid_evidence_url'
    if not all(isinstance(message[x], str) and message[x].strip() for x in ('sender', 'recipient', 'scope', 'payload_ref', 'status')):
        return 'ERROR', 'invalid_field'
    if message['type'] == 'ERROR' and not message.get('error_code'):
        return 'ERROR', 'missing_error_code'
    if not isinstance(verified_actor, str) or not verified_actor.strip():
        return 'ERROR', 'github_actor_unverified'
    if verified_actor != message['sender']:
        return 'ERROR', 'github_actor_mismatch'
    if authorized is None or authorized(verified_actor, message['scope']) is not True:
        return 'ERROR', 'authorization_unverified'
    if mid in seen:
        return ('DUPLICATE', 'already_seen') if seen[mid] == message else ('ERROR', 'message_id_conflict')
    return 'ACCEPT', 'transport_valid_only_no_cho_transition'
