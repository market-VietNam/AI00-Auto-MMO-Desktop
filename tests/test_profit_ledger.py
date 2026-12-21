import sqlite3
import unittest
from contextlib import closing
from ai00.security import Principal
from ai00 import profit_ledger as l

class LedgerTests(unittest.TestCase):
    def test_scoped_events(self):
        with closing(sqlite3.connect(":memory:")) as db:
            l.initialize(db)
            p=Principal(frozenset(["a","b"]))
            l.record(db,p,"a","1","received",100)
            l.record(db,p,"a","1","received",100)
            l.record(db,p,"b","1","cost",20)
            self.assertEqual(l.totals(db,p,"a")["received_vnd"],100)
            self.assertIsNone(l.totals(db,p,"a")["cost_vnd"])
            self.assertIsNone(l.totals(db,p,"b")["received_vnd"])
            self.assertFalse(l.totals(db,p,"a")["complete"])
            with self.assertRaises(ValueError):
                l.record(db,p,"a","1","received",101)
            with self.assertRaises(PermissionError):
                l.totals(db,p,"c")
