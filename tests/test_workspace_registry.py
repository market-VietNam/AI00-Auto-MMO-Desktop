import sqlite3
import tempfile
import unittest
import uuid
from pathlib import Path
from ai00 import workspace_registry as w

class WorkspaceRegistryTests(unittest.TestCase):
    def test_restart_twenty(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"registry.sqlite"
            db = sqlite3.connect(path)
            w.initialize(db)
            refs = [(str(i), str(uuid.uuid4())) for i in range(20)]
            revisions = [w.bind(db, s, "shopee", s, ref) for s,ref in refs]
            db.close()
            db = sqlite3.connect(path)
            try:
                for (s,ref),rev in zip(refs,revisions):
                    self.assertEqual(w.read(db,s,rev),("shopee",s,ref,0))
                with self.assertRaises(PermissionError):
                    w.read(db,"0",revisions[1])
            finally:
                db.close()
    def test_switch_requires_stop(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        w.initialize(db)
        ref = str(uuid.uuid4())
        old = w.bind(db,"a","shopee","old",ref)
        w.set_enabled(db,"a",old,True)
        with self.assertRaises(PermissionError):
            w.bind(db,"a","tiktok","new",ref,old)
        w.set_enabled(db,"a",old,False)
        new = w.bind(db,"a","tiktok","new",str(uuid.uuid4()),old)
        with self.assertRaises(PermissionError):
            w.read(db,"a",old)
        self.assertEqual(w.read(db,"a",new)[1],"new")
    def test_reject_raw_secret(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        w.initialize(db)
        with self.assertRaises(ValueError):
            w.bind(db,"a","shopee","a","fake-secret")
