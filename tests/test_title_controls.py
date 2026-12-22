import unittest
from ai00.platform_packaging import validate

class TitleControls(unittest.TestCase):
    def test_c1(self):
        policy = dict(width=1080, height=1920, max_duration_ms=60000, max_title_chars=100)
        metadata = dict(width=1080, height=1920, duration_ms=3000, disclosure='Affiliate')
        for title, valid in [('Ti\u1ebfng Vi\u1ec7t', True)] + [('A'+chr(c)+'B', False) for c in range(128,160)]:
            with self.subTest(title=repr(title)):
                result = validate(dict(metadata, title=title), policy)
                self.assertFalse(result['publish_allowed'])
                self.assertFalse(result['external_action_allowed'])
                self.assertEqual(result['metadata_valid'], valid)
