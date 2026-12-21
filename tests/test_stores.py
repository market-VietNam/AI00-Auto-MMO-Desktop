import sqlite3
import unittest
from ai00.stores import initialize, bulk_create, list_stores, set_active

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        initialize(self.db)

    def test_bulk_idempotent(self):
        first = bulk_create(self.db, "demo", 10)
        self.assertEqual(len(first), 10)
        self.assertEqual(first, bulk_create(self.db, "demo", 10))

    def test_individual_and_global_state(self):
        rows = bulk_create(self.db, "demo", 10)
        set_active(self.db, True, rows[0][0])
        self.assertEqual(sum(r[2] for r in list_stores(self.db)), 1)
        set_active(self.db, True)
        self.assertEqual(sum(r[2] for r in list_stores(self.db)), 10)
        set_active(self.db, False)
        self.assertEqual(sum(r[2] for r in list_stores(self.db)), 0)

    def test_invalid_count(self):
        with self.assertRaises(ValueError):
            bulk_create(self.db, "demo", 0)
