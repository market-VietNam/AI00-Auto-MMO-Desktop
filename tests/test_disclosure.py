import unittest
from ai00.platform_packaging import validate
class DisclosureTests(unittest.TestCase):
    def test_control_characters(self):
        p=dict(width=1080,height=1920,max_duration_ms=60000,max_title_chars=80)
        for disclosure in ('\x00','Affiliate\x1b','Affiliate\x85','Affiliate\x7f'):
            with self.subTest(disclosure=disclosure):
                r=validate(dict(width=1080,height=1920,duration_ms=1000,title='Demo',disclosure=disclosure),p)
                self.assertEqual(r['errors'],['disclosure'])
                self.assertIs(r['publish_allowed'],False)
                self.assertIs(r['external_action_allowed'],False)

    def test_multiline(self):
        p=dict(width=1080,height=1920,max_duration_ms=60000,max_title_chars=80)
        for disclosure, valid in [('Affiliate\nCommission', True), ('Affiliate\r\nCommission', True), ('Affiliate\rCommission', False), ('\n\r\n', False), ('Affiliate\n\x00', False)]:
            with self.subTest(disclosure=disclosure):
                r=validate(dict(width=1080,height=1920,duration_ms=1000,title='Demo',disclosure=disclosure),p)
                self.assertIs(r['metadata_valid'],valid)
                self.assertIs(r['publish_allowed'],False)
                self.assertIs(r['external_action_allowed'],False)
