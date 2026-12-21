import unittest
from ai00.product_scoring import score
class ScoringTests(unittest.TestCase):
    def test_scenarios(self):
        args=dict(commission_vnd=15000,conversion_bps=200,cancellation_bps=2000,qualified_clicks=100,cost_vnd=10000)
        self.assertEqual(score(**args)["expected_net_vnd"],14000)
        self.assertIsNone(score(**dict(args,conversion_bps=None)))
        self.assertEqual(score(**dict(args,cancellation_bps=10000))["expected_net_vnd"],-10000)
        with self.assertRaises(ValueError):
            score(**dict(args,conversion_bps=10001))
