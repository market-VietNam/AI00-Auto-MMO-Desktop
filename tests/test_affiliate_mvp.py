import unittest
from ai00.affiliate_mvp import draft

class AffiliateTests(unittest.TestCase):
    def test_draft(self):
        result=draft({"name":"Bình nước","source":"https://shopee.vn/product/1/2","observed_at":"2026-12-21T12:00:00+07:00","price_vnd":99000})
        self.assertFalse(result["publish_allowed"])
        self.assertIsNone(result["commission_vnd"])
        self.assertEqual(result["status"],"manual_review")
    def test_invalid_source(self):
        with self.assertRaises(ValueError):
            draft({"name":"Bình nước","source":"https://shopee.vn.example.com","observed_at":"2026-12-21T12:00:00+07:00"})

    def test_batch(self):
        from datetime import datetime
        from ai00.affiliate_mvp import research_batch
        now=datetime.fromisoformat("2026-12-21T15:00:00+07:00")
        rows=research_batch([
            {"name":"A","source":"https://shopee.vn/product/1/2","observed_at":"2026-12-01T12:00:00+07:00"},
            {"name":"B","source":"https://shop.tiktok.com/view/product/123","observed_at":"2026-12-21T12:00:00+07:00","price_vnd":99000}
        ],now)
        self.assertEqual(rows[0]["product"],"B")
        self.assertEqual(rows[0]["evidence_score"],70)
        self.assertIsNone(rows[0]["opportunity_score"])
        self.assertFalse(rows[0]["publish_allowed"])
