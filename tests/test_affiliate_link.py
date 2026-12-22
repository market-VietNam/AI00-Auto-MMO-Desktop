import unittest
from ai00.affiliate_link import validate

class LinkTests(unittest.TestCase):
    def check(self, url):
        return validate(url, allowed_hosts={'shop.example'}, tracking_key='aff', expected_id='abc')
    def test_valid(self):
        r=self.check('https://shop.example/item?aff=abc')
        self.assertTrue(r['structure_valid'])
        self.assertFalse(r['live_verified'])
        self.assertFalse(r['publish_allowed'])
    def test_invalid(self):
        for url in ['http://shop.example/item?aff=abc','https://shop.example.evil/item?aff=abc','https://user@shop.example/item?aff=abc','https://shop.example:443/item?aff=abc','https://shop.example/item?aff=wrong','https://shop.example/item?aff=abc&aff=abc','https://shop.example/item?aff=abc&AFF=abc','https://shop.example/item?aff=abc&next=x','https://shop.example/item?aff=abc#x','https://shop.example/item?aff=abc&x=%ZZ','https://shop.example/item?aff=abc&x=%0A','https://shop.example/item?aff=abc\n','https://shop.example/item?aff=abc&x=%FF']:
            with self.subTest(url=url):
                self.assertFalse(self.check(url)['structure_valid'])
    def test_missing_policy(self):
        self.assertFalse(validate('https://shop.example/item?aff=abc',allowed_hosts={'shop.example'},tracking_key='aff',expected_id='')['structure_valid'])
