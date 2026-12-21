import sqlite3
import unittest
from contextlib import closing
from ai00 import stores, memory

class MemoryTests(unittest.TestCase):
    def test_scope_and_duplicates(self):
        with closing(sqlite3.connect(":memory:")) as db:
            stores.initialize(db)
            a,b = [r[0] for r in stores.bulk_create(db,"demo",2)]
            memory.initialize(db)
            memory.save(db,a,"e","https://example.org/product",{"mock":1})
            self.assertIsNone(memory.read(db,b,"e"))
            memory.save(db,b,"e","https://example.org/product",{"mock":2})
            self.assertEqual(memory.read(db,a,"e")["payload"],{"mock":1})
            with self.assertRaises(sqlite3.IntegrityError):
                memory.save(db,a,"e","https://example.org/product",{})
    def test_invalid_source_and_store(self):
        with closing(sqlite3.connect(":memory:")) as db:
            stores.initialize(db)
            a = stores.bulk_create(db,"demo",1)[0][0]
            memory.initialize(db)
            with self.assertRaises(ValueError):
                memory.save(db,a,"e","https://example.org/?token=secret",{})
            with self.assertRaises(sqlite3.IntegrityError):
                memory.save(db,"unknown","e","https://example.org/product",{})
