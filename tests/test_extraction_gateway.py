import sqlite3
import unittest
from ai00.security import Principal
from ai00 import extraction_gateway as g

class ExtractionTests(unittest.TestCase):
    def test_shared_cap(self):
        with sqlite3.connect(":memory:") as db:
            g.initialize(db)
            p=Principal(frozenset(str(i) for i in range(20)))
            for i in range(266):
                g.cached_mock(db,p,str(i%20),"json",str(i))
            with self.assertRaises(PermissionError):
                g.cached_mock(db,p,"0","json","overflow")
            with self.assertRaises(ValueError):
                g.cached_mock(db,p,"0","topup","fixture")
            with self.assertRaises(PermissionError):
                g.cached_mock(db,p,"outside","page","fixture")
            with self.assertRaises(PermissionError):
                g.reserve_mock(db,p,"0","2099-01","page")
            with self.assertRaises(PermissionError):
                g.extract_live()

    def test_cache_scope(self):
        with sqlite3.connect(":memory:") as db:
            g.initialize(db)
            p=Principal(frozenset(("a","b")))
            first=g.cached_mock(db,p,"a","page","fixture")
            self.assertEqual(first,g.cached_mock(db,p,"a","page","fixture"))
            self.assertNotEqual(first,g.cached_mock(db,p,"b","page","fixture"))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM extraction_reservations").fetchone()[0],2)
