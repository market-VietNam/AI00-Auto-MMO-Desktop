import unittest, sqlite3
from contextlib import closing
from ai00.security import Principal
from ai00 import profit_ledger as l
from ai00.reconciliation import compare_statement

class ReconciliationTests(unittest.TestCase):
    def test_statement(self):
        with closing(sqlite3.connect(":memory:")) as db:
            l.initialize(db)
            p=Principal(frozenset(["a"]))
            statement=dict(received_vnd=100,cost_vnd=20,reversal_vnd=10)
            l.record(db,p,"a","r","received",100)
            l.record(db,p,"a","c","cost",20)
            self.assertFalse(compare_statement(db,p,"a",statement)["matched"])
            l.record(db,p,"a","x","reversal",10)
            result=compare_statement(db,p,"a",statement)
            self.assertEqual(result["fixture_net_vnd"],70)
            self.assertFalse(result["verified"])
            self.assertFalse(result["external_action_allowed"])
            self.assertFalse(compare_statement(db,p,"a",dict(statement,cost_vnd=21))["matched"])
