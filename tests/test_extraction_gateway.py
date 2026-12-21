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
                g.reserve_mock(db,p,str(i%20),"2026-12","json")
            with self.assertRaises(PermissionError):
                g.reserve_mock(db,p,"0","2026-12","json")
            with self.assertRaises(PermissionError):
                g.reserve_mock(db,p,"0","2026-12","topup")
            with self.assertRaises(PermissionError):
                g.reserve_mock(db,p,"outside","2026-12","page")
            with self.assertRaises(PermissionError):
                g.extract_live()
