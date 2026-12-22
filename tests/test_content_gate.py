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


    def test_bound_package(self):
        import sqlite3
        import uuid
        from contextlib import closing
        from ai00.security import Principal
        from ai00.workspace_registry import initialize, bind
        from ai00.content_gate import review_bound_package
        with closing(sqlite3.connect(":memory:")) as db:
            initialize(db)
            revision = bind(db, "a", "mock", "account-a", str(uuid.uuid4()))
            principal = Principal(frozenset(["a"]))
            policy = dict(workspace="a", revision=revision, platform="mock", account="account-a",
                          allowed_hosts=["shop.example"], tracking_key="aff", expected_id="a")
            metadata = dict(title="Bình nước", description="Thông tin sản phẩm", hook="Tìm hiểu bình nước",
                            cta="Xem sản phẩm", keywords=["bình nước"], disclosure="Tiếp thị liên kết",
                            affiliate_url="https://shop.example/item?aff=a")
            def run(p=principal, rev=revision, pol=policy, meta=metadata):
                return review_bound_package(db,p,"a",rev,"Bình nước",{"source_verified":True},meta,affiliate_policy=pol)
            result = run()
            self.assertEqual(result["flags"], [])
            self.assertTrue(result["affiliate"]["structure_valid"])
            self.assertFalse(result["publish_allowed"])
            self.assertFalse(result["seo_marketing_verified"])
            self.assertFalse(result["affiliate"]["live_verified"])
            self.assertIn("invalid_affiliate_link",run(meta=dict(metadata,affiliate_url="https://shop.example/item?aff=b"))["flags"])
            self.assertIn("missing_affiliate_disclosure",run(meta=dict(metadata,disclosure=""))["flags"])
            self.assertIn("claim_review_title",run(meta=dict(metadata,title="Cam kết 100%"))["flags"])
            with self.assertRaises(PermissionError):
                run(pol=dict(policy,account="account-b"))
            with self.assertRaises(PermissionError):
                run(p=Principal(frozenset(["b"])))
            with self.assertRaises(PermissionError):
                run(rev="stale")
