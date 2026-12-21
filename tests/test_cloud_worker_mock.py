import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from ai00.security import Principal
from ai00 import cloud_worker_mock as w

class CloudWorkerTests(unittest.TestCase):
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"mock.sqlite"
            p=Principal(frozenset(["shop"]))
            flags=dict(local_available=False,cloud_allowed=True,free_quota_verified=True,ownership_clear=True)
            with closing(sqlite3.connect(path)) as db:
                w.initialize(db)
                result=w.execute(db,p,"shop","job",**flags)
                self.assertEqual(result["state"],"done")
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(result,w.execute(db,p,"shop","job",**flags))
                self.assertEqual(db.execute("SELECT count(*) FROM cloud_mock_results").fetchone()[0],1)
                self.assertEqual(w.execute(db,p,"shop","job",**dict(flags,ownership_clear=False))["state"],"review")
                with self.assertRaises(PermissionError):
                    w.execute(db,p,"other","job",**flags)
