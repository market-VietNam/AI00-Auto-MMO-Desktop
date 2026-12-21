import sqlite3
import unittest
from contextlib import closing
from ai00.security import Principal
from ai00 import profit_ledger as l
from ai00.mvp_review import review

class MVPReviewTests(unittest.TestCase):
    def test_fail_closed(self):
        with closing(sqlite3.connect(":memory:")) as db:
            l.initialize(db)
            p=Principal(frozenset(["a"]))
            l.record(db,p,"a","1","received",100)
            scenario=dict(commission_vnd=15000,conversion_bps=200,cancellation_bps=2000,qualified_clicks=100,cost_vnd=10000)
            result=review(db,p,"a",scenario)
            self.assertEqual(result["scenario"]["expected_net_vnd"],14000)
            self.assertIsNone(result["actual"]["net_vnd"])
            self.assertEqual(result["actual"]["decision"],"pause_risk")
            self.assertFalse(result["external_action_allowed"])
            with self.assertRaises(PermissionError):
                review(db,p,"b",scenario)
