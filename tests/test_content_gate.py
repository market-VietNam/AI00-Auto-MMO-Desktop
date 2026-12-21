import unittest
from ai00.content_gate import generate, review

class ContentGateTests(unittest.TestCase):
    def test_risky_claims(self):
        result=review("Cam kết chữa khỏi 100%",{})
        self.assertIn("potential_unsubstantiated_claim",result["flags"])
        self.assertIn("numeric_claim_requires_verification",result["flags"])
        self.assertFalse(result["publish_allowed"])
    def test_injected_generator(self):
        result=generate({"product":"Bình nước"},lambda brief:"Tìm hiểu "+brief["product"])
        self.assertIn("unverified_source",result["flags"])
        self.assertEqual(result["status"],"manual_review")
        self.assertFalse(result["publish_allowed"])
