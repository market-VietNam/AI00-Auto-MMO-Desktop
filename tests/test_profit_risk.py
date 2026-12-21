import unittest
from ai00.profit_risk import assess

class ProfitRiskTests(unittest.TestCase):
    def test_decisions(self):
        flags=dict(complete=True,risk_clear=True,sample_sufficient=True)
        self.assertEqual(assess(100,30,**flags)["net_vnd"],70)
        self.assertEqual(assess(100,None,**flags)["decision"],"collect_evidence")
        self.assertEqual(assess(100,30,**dict(flags,risk_clear=False))["decision"],"pause_risk")
        self.assertEqual(assess(10,30,**flags)["decision"],"review_stop")
        self.assertFalse(assess(100,30,**flags)["external_action_allowed"])
