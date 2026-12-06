import unittest
from github_adapter import validate_github_comment

URL = 'https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/133#issuecomment-123'
REPO = 'josxtm/FM1-USB-MULTIBOOT-'
MSG = dict(message_id='req1', correlation_id='req1', sender='jose', recipient='javier', type='REQUEST', scope='docs', payload_ref='issue:133', timestamp_utc='2026-12-06T12:00:00Z', status='proposed', evidence_url=URL)
COMMENT = {'user': {'login': 'jose', 'type': 'User'}, 'html_url': URL}
ALLOW = lambda actor, scope: actor == 'jose' and scope == 'docs'

class GithubBoundaryTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_github_comment(MSG, COMMENT, {}, ALLOW, REPO)[0], 'ACCEPT')
    def test_actor_spoof(self):
        self.assertEqual(validate_github_comment(MSG, {**COMMENT, 'user': {'login':'attacker','type':'User'}}, {}, ALLOW, REPO)[1], 'github_actor_mismatch')
    def test_url_spoof(self):
        self.assertEqual(validate_github_comment(MSG, {**COMMENT, 'html_url':URL.replace('github.com/','github.com.evil/')}, {}, ALLOW, REPO)[1], 'github_comment_url_mismatch')
    def test_evidence_mismatch(self):
        self.assertEqual(validate_github_comment({**MSG,'evidence_url':URL+'other'}, COMMENT, {}, ALLOW, REPO)[1], 'github_evidence_mismatch')
    def test_missing_metadata(self):
        self.assertEqual(validate_github_comment(MSG, {}, {}, ALLOW, REPO)[1], 'github_metadata_missing')
    def test_bot_rejected(self):
        self.assertEqual(validate_github_comment(MSG, {**COMMENT,'user':{'login':'jose','type':'Bot'}}, {}, ALLOW, REPO)[1], 'bot_not_authorized')
if __name__ == '__main__': unittest.main()
