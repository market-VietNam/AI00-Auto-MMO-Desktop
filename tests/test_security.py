import sqlite3
import unittest
from contextlib import closing
from ai00 import stores
from ai00.security import Principal, dispatch_allowed

class SecurityTests(unittest.TestCase):
    def test_fail_closed(self):
        with closing(sqlite3.connect(":memory:")) as db:
            stores.initialize(db)
            a,b=[r[0] for r in stores.bulk_create(db,"demo",2)]
            p=Principal(frozenset([a]))
            stores.set_active(db,True)
            self.assertFalse(dispatch_allowed(db,p,a))
            self.assertTrue(dispatch_allowed(db,p,a,stopped=False))
            with self.assertRaises(PermissionError):
                dispatch_allowed(db,p,b,stopped=False)
            stores.set_active(db,False,a)
            self.assertFalse(dispatch_allowed(db,p,a,stopped=False))
