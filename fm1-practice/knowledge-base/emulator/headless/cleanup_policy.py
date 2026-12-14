"""Pure cleanup planner. Never calls a delete API or grants authority."""
import re

HEX = re.compile(r'[0-9a-f]{64}')


def evaluate(record):
    """Trusted control-plane projection only; not authentication of input claims."""
    denied = {'status': 'KEEP', 'delete_artifact_ids': [], 'delete_logs': False}
    try:
        if set(record) != {'schema', 'request_sha256', 'receipt_sha256', 'artifact_sha256',
                           'run_id', 'run_attempt', 'artifact_id', 'run_terminal',
                           'capture_verified', 'archive', 'ack'}:
            return denied
        if record['schema'] != 'fm1.cleanup.evidence/v1':
            return denied
        for key in ('request_sha256', 'receipt_sha256', 'artifact_sha256'):
            if not isinstance(record[key], str) or not HEX.fullmatch(record[key]):
                return denied
        for key in ('run_id', 'run_attempt', 'artifact_id'):
            if type(record[key]) is not int or record[key] <= 0:
                return denied
        if record['run_terminal'] is not True or record['capture_verified'] is not True:
            return denied
        copies = record['archive']
        if set(copies) != {'drive', 'dropbox'}:
            return denied
        for copy in copies.values():
            if set(copy) != {'readback_verified', 'artifact_sha256'}:
                return denied
            if copy['readback_verified'] is not True or copy['artifact_sha256'] != record['artifact_sha256']:
                return denied
        ack = record['ack']
        if set(ack) != {'authorized_consumer', 'request_sha256', 'receipt_sha256', 'artifact_sha256'}:
            return denied
        if ack['authorized_consumer'] is not True or any(ack[k] != record[k] for k in ('request_sha256', 'receipt_sha256', 'artifact_sha256')):
            return denied
        return {'status': 'ELIGIBLE_FOR_REVIEW', 'run_id': record['run_id'],
                'run_attempt': record['run_attempt'], 'delete_artifact_ids': [record['artifact_id']],
                'delete_logs': False}
    except (TypeError, KeyError, AttributeError):
        return denied
