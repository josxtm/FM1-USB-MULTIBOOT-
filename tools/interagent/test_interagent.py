import unittest
from copy import deepcopy
from interagent import validate

REQ = dict(message_id='req1', correlation_id='req1', sender='jose', recipient='javier', type='REQUEST', scope='docs', payload_ref='issue:133', timestamp_utc='2026-12-06T12:00:00Z', status='proposed', evidence_url='https://github.com/example/repo/issues/133')
ALLOW = lambda sender, scope: sender in ('jose', 'javier') and scope == 'docs'

class TransportTests(unittest.TestCase):
    def test_request_ack_result(self):
        seen = {}
        self.assertEqual(validate(REQ, seen, ALLOW, verified_actor='jose')[0], 'ACCEPT')
        seen['req1'] = deepcopy(REQ)
        for kind in ('ACK', 'RESULT'):
            m = dict(REQ, message_id=kind.lower()+'1', type=kind, sender='javier', recipient='jose', in_reply_to='req1')
            self.assertEqual(validate(m, seen, ALLOW, verified_actor='javier')[0], 'ACCEPT')
            seen[m['message_id']] = m
    def test_duplicate(self):
        self.assertEqual(validate(REQ, {'req1':deepcopy(REQ)}, ALLOW, verified_actor='jose')[0], 'DUPLICATE')
    def test_conflict(self):
        self.assertEqual(validate(dict(REQ, status='changed'), {'req1':REQ}, ALLOW, verified_actor='jose'), ('ERROR','message_id_conflict'))
    def test_wrong_correlation(self):
        self.assertEqual(validate(dict(REQ, message_id='ack1',type='ACK',correlation_id='absent'), {}, ALLOW, verified_actor='jose')[1], 'unknown_request')
    def test_sender_requires_external_identity(self):
        self.assertEqual(validate(REQ, {}, None, verified_actor='jose')[1], 'authorization_unverified')
    def test_wrong_scope(self):
        self.assertEqual(validate(dict(REQ,scope='firmware'), {}, ALLOW, verified_actor='jose')[1], 'authorization_unverified')
    def test_no_cho_transition(self):
        self.assertIn('no_cho_transition',validate(REQ,{},ALLOW,verified_actor='jose')[1])
    def test_no_integration_claim(self):
        self.assertIn('no_cho_transition',validate(REQ,{},ALLOW,verified_actor='jose')[1])
    def test_timeout_not_implemented(self):
        self.assertFalse(hasattr(__import__('interagent'), 'retry'))
    def test_equivalent_requests_not_deduped_by_id(self):
        self.assertEqual(validate(dict(REQ,message_id='req2',correlation_id='req2'),{'req1':REQ},ALLOW,verified_actor='jose')[0], 'ACCEPT')
    def test_invalid_timestamp(self):
        self.assertEqual(validate(dict(REQ,timestamp_utc='not-a-date'),{},ALLOW,verified_actor='jose')[1],'invalid_timestamp')
    def test_duplicate_without_authorization_rejected(self):
        self.assertEqual(validate(REQ, {'req1':deepcopy(REQ)}, None, verified_actor='jose')[1], 'authorization_unverified')
    def test_evidence_host_spoof_rejected(self):
        m = dict(REQ, evidence_url='https://github.com.evil.example/issue')
        self.assertEqual(validate(m, {}, ALLOW, verified_actor='jose')[1], 'invalid_evidence_url')
    def test_evidence_userinfo_spoof_rejected(self):
        m = dict(REQ, evidence_url='https://github.com@evil.example/issue')
        self.assertEqual(validate(m, {}, ALLOW, verified_actor='jose')[1], 'invalid_evidence_url')
    def test_error_requires_code(self):
        m = dict(REQ, message_id='err1', type='ERROR', sender='javier', recipient='jose', in_reply_to='req1')
        self.assertEqual(validate(m, {'req1':REQ}, ALLOW, verified_actor='javier')[1], 'missing_error_code')
    def test_missing_verified_actor_rejected(self):
        self.assertEqual(validate(REQ, {}, ALLOW)[1], 'github_actor_unverified')
    def test_spoofed_sender_rejected(self):
        self.assertEqual(validate(REQ, {}, ALLOW, verified_actor='attacker')[1], 'github_actor_mismatch')
    def test_reply_party_mismatch(self):
        m = dict(REQ, message_id='ack1', type='ACK', in_reply_to='req1')
        self.assertEqual(validate(m, {'req1':REQ}, ALLOW, verified_actor='jose')[1], 'reply_party_mismatch')
    def test_reply_missing_parent(self):
        m = dict(REQ, message_id='ack1', type='ACK', sender='javier', recipient='jose')
        self.assertEqual(validate(m, {'req1':REQ}, ALLOW, verified_actor='javier')[1], 'missing_parent')
    def test_reply_parent_other_request(self):
        other = dict(REQ, message_id='req2', correlation_id='req2')
        m = dict(REQ, message_id='ack1', type='ACK', sender='javier', recipient='jose', in_reply_to='req2')
        self.assertEqual(validate(m, {'req1':REQ, 'req2':other}, ALLOW, verified_actor='javier')[1], 'parent_correlation_mismatch')
    def test_authorization_callback_exception(self):
        def broken(actor, scope):
            raise RuntimeError('permission service unavailable')
        self.assertEqual(validate(REQ, {}, broken, verified_actor='jose')[1], 'authorization_unverified')
    def test_invalid_seen_store(self):
        self.assertEqual(validate(REQ, None, ALLOW, verified_actor='jose')[1], 'invalid_seen_store')
    def test_missing_fields(self):
        self.assertEqual(validate({}, {}, ALLOW, verified_actor='jose')[1], 'missing_required_fields')

if __name__ == '__main__': unittest.main()
