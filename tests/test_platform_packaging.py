import unittest
from ai00.platform_packaging import validate

class PackagingTests(unittest.TestCase):
    def test_local_policy(self):
        policy = dict(width=1080, height=1920, max_duration_ms=60000, max_title_chars=80)
        good = dict(width=1080, height=1920, duration_ms=60000, title='Demo', disclosure='Affiliate')
        for patch, error in [({}, None), ({'width': True}, 'width'), ({'height': 1080}, 'height'), ({'duration_ms': 60001}, 'duration_ms'), ({'duration_ms': True}, 'duration_ms'), ({'title': ' '}, 'title'), ({'title': 'a'*81}, 'title'), ({'title': 'a\n'}, 'title'), ({'disclosure': None}, 'disclosure')]:
            with self.subTest(patch=patch):
                result = validate(dict(good, **patch), policy)
                self.assertEqual(result['errors'], [error] if error else [])
                self.assertEqual(result['metadata_valid'], error is None)
                self.assertIs(result['publish_allowed'], False)
                self.assertIs(result['external_action_allowed'], False)
                self.assertEqual(result['status'], 'pending_human')
        self.assertEqual(validate(good, {})['errors'], ['invalid_policy'])
        self.assertEqual(validate(None, policy)['errors'], ['invalid_metadata'])
