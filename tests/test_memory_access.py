import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from ai00 import stores,memory
from ai00.memory_access import ScopedMemory
from ai00.backup import copy_database
from ai00.security import Principal

class AccessTests(unittest.TestCase):
    def test_scoped_adapter(self):
        with closing(sqlite3.connect(":memory:")) as db:
            stores.initialize(db)
            a,b=[r[0] for r in stores.bulk_create(db,"demo",2)]
            memory.initialize(db)
            ScopedMemory(db,a,Principal(frozenset([a]))).save("e","https://example.org/product",{"mock":True})
            with self.assertRaises(PermissionError):
                ScopedMemory(db,b,Principal(frozenset([a])))
            self.assertIsNone(ScopedMemory(db,b,Principal(frozenset([b]))).read("e"))
    def test_backup_restore(self):
        with TemporaryDirectory() as tmp:
            src,bak,dst=[Path(tmp)/n for n in ("src.db","backup.db","restore.db")]
            with closing(sqlite3.connect(src)) as db:
                stores.initialize(db)
                a=stores.bulk_create(db,"demo",1)[0][0]
                memory.initialize(db)
                ScopedMemory(db,a,Principal(frozenset([a]))).save("e","https://example.org/product",{"mock":True})
            copy_database(src,bak)
            copy_database(bak,dst)
            with closing(sqlite3.connect(dst)) as db:
                self.assertEqual(ScopedMemory(db,a,Principal(frozenset([a]))).read("e")["payload"],{"mock":True})
            with self.assertRaises(FileExistsError):
                copy_database(bak,dst)
