import unittest
from ai00.content_gate import review


class StrictSourceVerificationTests(unittest.TestCase):
    def test_only_boolean_true_verifies_source(self):
        cases = [{}, *({"source_verified": v} for v in
                       (True, False, None, "false", "true", 1, 0, [True], {"verified": True}, "", []) )]
        for evidence in cases:
            with self.subTest(evidence=evidence):
                result = review("Product overview", evidence)
                self.assertEqual("unverified_source" in result["flags"],
                                 evidence.get("source_verified") is not True)
                self.assertIs(result["publish_allowed"], False)
                self.assertEqual(result["status"], "manual_review")


if __name__ == "__main__":
    unittest.main()
