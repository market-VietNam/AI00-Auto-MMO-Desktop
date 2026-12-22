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

    def test_transactions(self):
        from ai00.reconciliation import compare_transactions
        with closing(sqlite3.connect(":memory:")) as db:
            l.initialize(db)
            p=Principal(frozenset(["a","b"]))
            l.record(db,p,"a","r","received",100)
            l.record(db,p,"a","c","cost",20)
            l.record(db,p,"b","r","received",999)
            rows=[dict(event_id="r",kind="received",amount=100),dict(event_id="c",kind="cost",amount=20)]
            result=compare_transactions(db,p,"a",rows)
            self.assertEqual(result["fixture_net_vnd"],80)
            self.assertFalse(result["verified"])
            self.assertEqual(compare_transactions(db,p,"a",rows[:1])["extra"],["c"])
            self.assertEqual(compare_transactions(db,p,"a",[dict(rows[0],event_id="other"),rows[1]])["missing"],["other"])
            self.assertEqual(compare_transactions(db,p,"a",[dict(rows[0],amount=99),rows[1]])["conflicts"],["r"])
            with self.assertRaises(ValueError):
                compare_transactions(db,p,"a",rows+rows)
